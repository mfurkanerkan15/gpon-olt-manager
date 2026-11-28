import pytest

from olt_manager import (
    build_register_commands,
    calculate_vlan,
    validate_fsp,
    validate_int_range,
    validate_sn,
)


class TestValidateSn:
    def test_valid_sn_strips_whitespace(self):
        assert validate_sn("  485754434F0AB99E  ") == "485754434F0AB99E"

    @pytest.mark.parametrize("bad_sn", ["", "   ", None, "ABC", "A" * 33])
    def test_invalid_length_or_empty(self, bad_sn):
        with pytest.raises(ValueError):
            validate_sn(bad_sn)

    @pytest.mark.parametrize("bad_sn", ["4857;reboot", "4857&dir", "4857\nquit", "4857|cat", "4857-123"])
    def test_rejects_special_and_dangerous_chars(self, bad_sn):
        with pytest.raises(ValueError):
            validate_sn(bad_sn)


class TestValidateFsp:
    def test_valid_fsp(self):
        assert validate_fsp("0/1/7") == (0, 1, 7)
        assert validate_fsp(" 0/2/14 ") == (0, 2, 14)

    @pytest.mark.parametrize("bad_fsp", ["", None, "0/1", "0/1/2/3", "a/1/7", "0/1/7;quit"])
    def test_invalid_fsp_format(self, bad_fsp):
        with pytest.raises(ValueError):
            validate_fsp(bad_fsp)

    @pytest.mark.parametrize("out_of_range", ["100/0/0", "0/100/0", "0/0/100"])
    def test_fsp_out_of_range(self, out_of_range):
        with pytest.raises(ValueError):
            validate_fsp(out_of_range)


class TestValidateIntRange:
    def test_valid_bounds(self):
        assert validate_int_range("1", "VLAN ID", 1, 4094) == 1
        assert validate_int_range(4094, "VLAN ID", 1, 4094) == 4094

    @pytest.mark.parametrize("bad_val", ["abc", None, 0, 4095])
    def test_invalid_type_or_bounds(self, bad_val):
        with pytest.raises(ValueError):
            validate_int_range(bad_val, "VLAN ID", 1, 4094)


class TestCalculateVlan:
    def test_sample_slot_port_calculations(self):
        assert calculate_vlan(1, 7) == 2031
        assert calculate_vlan(2, 14) == 2062
        assert calculate_vlan(0, 0) == 2000

    def test_invalid_slot_or_port_raises(self):
        with pytest.raises(ValueError):
            calculate_vlan(-1, 0)
        with pytest.raises(ValueError):
            calculate_vlan(99, 0)


class TestBuildRegisterCommands:
    def test_builds_expected_huawei_cli_sequence(self):
        cmds = build_register_commands(
            fsp="0/1/7",
            sn="485754434F0AB99E",
            line_profile=10,
            srv_profile=1,
            vlan=2031,
            gemport=1,
            user_vlan=1,
        )
        assert cmds == [
            "interface gpon 0/1",
            "ont confirm 7 sn-auth 485754434F0AB99E omci ont-lineprofile-id 10 ont-srvprofile-id 1",
            "display ont info by-sn 485754434F0AB99E",
            "quit",
            "service-port vlan 2031 gpon 0/1/7 ont <ONT_ID> gemport 1 multi-service user-vlan 1 tag-transform translate",
        ]

    def test_custom_ont_id_and_invalid_vlan(self):
        cmds = build_register_commands("0/2/14", "5A544547DCE1E885", 10, 1, 2062, ont_id="7")
        assert "ont 7 gemport 1" in cmds[-1]

        with pytest.raises(ValueError):
            build_register_commands("0/2/14", "5A544547DCE1E885", 10, 1, 5000)
