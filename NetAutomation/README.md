# Cisco Multi-Router Network Automation & Health Monitoring Engine

![System Architecture](assets/architecture.png)

A modular, configuration-driven network automation and telemetry solution built with **Python 3** and **Netmiko** to automate pre-change backups, apply dynamic per-device configurations, and monitor real-time health metrics across a multi-router Cisco IOS topology in **GNS3**.

---

## 🎯 Core Capabilities & Engineering Highlights

* **Automated Pre-Change Backups (`network_automator.py`):**
  * Establishes secure SSH sessions across target routers and captures `running-config` snapshots prior to executing any modifications.
  * Archives timestamped backups using the standardized `{hostname}_{YYYY-MM-DD_HH-MM-SS}.cfg` naming convention inside `backups/` to guarantee rapid rollback capability.
* **Decoupled, Configuration-Driven Inventory (`devices.json`):**
  * Separates device credentials, SSH parameters, and per-node configuration commands from the core Python logic—eliminating hardcoded values.
  * Dynamically assigns unique `Loopback0` Router-IDs per router and persists all configuration changes to NVRAM (`write memory`).
* **Structured Telemetry & Health Parsing (`network_monitor.py`):**
  * Parses raw Cisco IOS CLI outputs using Regular Expressions to extract 5-minute CPU utilization, RAM usage percentage, and Layer 1/Layer 2 interface states (`up/up`).
  * Exports clean, machine-readable **JSON** telemetry (`network_health_report.json`) ready for integration with external monitoring dashboards and alerting pipelines.

---

## 🏗️ Network Architecture & Addressing Table

The host-to-lab connectivity is established by bridging the GNS3 **Cloud** node directly to Linux's virtual bridge interface (`virbr0`), enabling seamless Layer 2/Layer 3 reachability between the Ubuntu automation host and virtualized routers within the `192.168.122.0/24` management subnet.

| Node | Hardware Platform | Network Role | Management IP | Loopback0 (Router-ID) |
| :--- | :--- | :--- | :--- | :--- |
| **R1** | Cisco 7200 Series | Core / Edge Router 1 | `192.168.122.201/24` | `1.1.1.1/32` |
| **R2** | Cisco 7200 Series | Core / Edge Router 2 | `192.168.122.202/24` | `2.2.2.2/32` |
| **R3** | Cisco 7200 Series | Core / Edge Router 3 | `192.168.122.203/24` | `3.3.3.3/32` |
| **Switch1** | Ethernet Switch | Central L2 Access | — | — |

---

## 📂 Repository Structure

```text
NetAutomation/
├── assets/
│   └── architecture.png         # System architecture & data-flow diagram
├── backups/                     # Timestamped running-config archives
├── devices.json                 # Dynamic device inventory & per-router configs
├── NetAutoEngine.gns3           # GNS3 network topology file
├── network_automator.py         # Pre-change backup & configuration engine
├── network_monitor.py           # Resource & interface telemetry collector
├── network_health_report.json   # Structured JSON health telemetry output
├── .gitignore                   # Excludes GNS3 runtime binaries and Python cache
└── README.md                    # Project documentation
```

---

## 📊 Sample Telemetry Output (`network_health_report.json`)

Running the monitoring script collects live system resources and interface statuses across all online nodes into a structured JSON report:

```json
{
    "R1": {
        "ip": "192.168.122.201",
        "status": "ONLINE",
        "system_metrics": {
            "cpu_five_min_percent": 4,
            "memory_used_percent": 7.64
        },
        "interfaces": [
            {
                "interface": "FastEthernet0/0",
                "ip_address": "192.168.122.201",
                "status": "up",
                "protocol": "up"
            }
        ]
    }
}
```

---

## 🛠️ Troubleshooting & Engineering Notes

* **Legacy Cisco IOS SSH Compatibility:** Older Cisco IOS images (such as the C7200 platform) rely on legacy Key Exchange (KEX) and cipher suites compared to modern Ubuntu OpenSSH clients. Setting `ssh_strict: false` and `system_host_keys: false` per node in `devices.json` ensures reliable, non-interactive SSH authentication without manual host-key prompts.
* **Clean Version Control Hygiene:** A tailored `.gitignore` excludes bulky GNS3 runtime artifacts, NVRAM binaries, and simulator logs (`project-files/`), keeping the repository lightweight with only the topology file (`NetAutoEngine.gns3`) and operational source code tracked.

---

## 🚀 Quick Start & Usage

1. **Clone the repository and install dependencies:**
   ```bash
   git clone <your-repository-url>
   cd NetAutomation
   pip install netmiko
   ```

2. **Execute automated backups and configuration deployment:**
   ```bash
   python3 network_automator.py
   ```

3. **Collect health metrics and inspect the JSON report:**
   ```bash
   python3 network_monitor.py
   cat network_health_report.json
   ```
