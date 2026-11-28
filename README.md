# GPON OLT Manager

<p align="center">
  <b>Provisioning, Deprovisioning & VLAN Management Tool for Huawei GPON OLTs (MA5680T)</b><br>
  <i>PySide6 (Qt6) GUI, Automatic ONT Discovery, CLI Command Preview & Dynamic VLAN Calculation</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/GUI-PySide6%20(Qt6)-41CD52?logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/OLT-Huawei%20MA5680T-E60012?logo=huawei&logoColor=white" alt="Huawei OLT">
  <a href="https://github.com/mfurkanerkan15/gpon-olt-manager/actions/workflows/tests.yml"><img src="https://github.com/mfurkanerkan15/gpon-olt-manager/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"></a>
</p>

---

## Preview

<p align="center">
  <img src="gpon_olt_manager_gui.png" width="95%" alt="GPON OLT Manager GUI Screenshot">
</p>

> **Language Note:** This documentation is written in English, while the desktop GUI is in Turkish for field operators.

---

## Why This Tool?

Field and NOC engineers often repeat the same error-prone CLI sequence—running `display ont autofind all`, confirming the ONT with line/service profiles, looking up the assigned `ONT-ID`, and binding a `service-port` VLAN—every time a new subscriber modem is brought online. **GPON OLT Manager** replaces those manual steps with a single validated desktop workflow, reducing typos and preventing misconfigurations before commands reach the OLT.

Originally developed and validated against a live **Huawei MA5680T** OLT via **Netmiko**, this public repository includes a built-in **simulation driver** so every workflow can be tested and demonstrated without physical OLT hardware or network access.

---

## Features

- **Hardware-Free Simulation Mode:** Includes a built-in mock driver (`host: mock`) that simulates Huawei CLI responses, autofind discovery queues, and error handling—making it easy to test and demo without an OLT.
- **ONT Discovery (Autofind):** Scans and lists unconfigured ONTs with serial numbers, equipment models, firmware versions, and detection timestamps.
- **ONT Registration & VLAN Provisioning:** Automates `ont confirm`, captures the dynamically assigned `ONT-ID`, and configures the corresponding `service-port vlan` with tag transformation rules.
- **CLI Command Preview (Dry-Run Confirmation):** Displays the exact Huawei CLI commands (`interface gpon`, `ont confirm`, `service-port vlan`) in a confirmation dialog before sending anything to the device.
- **Port-Based VLAN Calculation:** Automatically calculates the VLAN ID from the selected `F/S/P` location using an example operator-specific scheme:
  $$\text{VLAN} = 2000 + (\text{Slot} \times 24) + \text{Port}$$
- **ONT Deprovisioning:** Locates active service-ports for a given serial number, runs `undo service-port`, and de-registers the ONT from the GPON interface.
- **Input Validation & Safety Checks:**
  - Sanitization against special characters (`;`, `&`, `|`, `$`, newlines, etc.) to prevent malformed CLI inputs.
  - Regex and range validation for Serial Numbers, Frame/Slot/Port (`F/S/P`), VLANs, and Profile IDs.
  - Defaults to **SSH (port 22)** and displays a security warning when switching to unencrypted **Telnet (port 23)**.
- **Asynchronous Execution & Logging:** Uses `QThread` workers so the UI stays responsive, alongside a real-time log console and rotating file logs (`RotatingFileHandler`) that never log credentials.

---

## Architecture & Workflow

```mermaid
flowchart TD
    A[PySide6 Graphical Interface] -->|User Action| B[OLTWorker / QThread]
    B -->|Parameter Validation & Preview| C[HuaweiOLT Engine]
    C -->|Sanitize & Validate| D{Inputs Valid?}
    D -->|No| E[Show Warning Dialog]
    D -->|Yes| F[CLI / Simulation Engine]
    F -->|1. ont confirm| G[ONT Provisioned]
    G -->|2. display ont info by-sn| H[Detect ONT-ID]
    H -->|3. service-port vlan| I[Bind VLAN & Service Port]
    I -->|Log Output| A
```

---

## Installation & Quick Start

### 1. Prerequisites
- Python 3.10 or higher
- `pip` package manager

### 2. Clone the Repository
```bash
git clone https://github.com/mfurkanerkan15/gpon-olt-manager.git
cd gpon-olt-manager
```

### 3. Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run Application
```bash
python main.py
```

---

## Usage (Simulation Mode)

1. Launch the application using `python main.py`.
2. Click **"OLT'YE BAĞLAN"** (default `mock` host and `SSH` are pre-configured).
3. Click **"YENİ ONT'LERİ BUL"** to load the simulated list of unconfigured ONTs.
4. Select an ONT from the table (VLAN ID is calculated automatically from `F/S/P`) and click **"SEÇİLİ ONT'Yİ KAYDET"**.
5. Review the **CLI Command Preview** dialog and confirm to execute provisioning.
6. To remove a modem, enter its serial number in the deprovisioning box and click **"KAYDI SİL"**.
7. Use **"Log Dosyasını Aç"** to inspect the local log file.

---

## Running Tests

Pure validation, VLAN calculation, and CLI command-generation helpers can be tested independently of the GUI using `pytest`:

```bash
pip install pytest
pytest -v
```

---

## Configuration Parameters

| Parameter | Description | Default |
|---|---|---|
| **VLAN ID** | Service VLAN tag (1-4094) | `2024` |
| **Line Profile ID** | DBA & T-CONT bandwidth mapping profile (1-4096) | `10` |
| **Service Profile ID** | Hardware capability / port match profile (1-4096) | `1` |
| **Gemport ID** | GPON encapsulation channel ID (1-128) | `1` |
| **User VLAN** | Customer-side VLAN tag mapping (1-4094) | `1` |

---

## License

This project is licensed under the [MIT License](LICENSE).

<p align="center">
  Developed by <b>Muhammed Furkan Erkan</b>
</p>
