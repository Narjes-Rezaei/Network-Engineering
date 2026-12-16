import json
import re
from netmiko import ConnectHandler

def load_devices(file_path="devices.json"):
    with open(file_path, "r") as f:
        return json.load(f)

def parse_cpu_memory(net_connect):
    """استخراج میزان مصرف CPU و حافظه RAM"""
    cpu_output = net_connect.send_command("show processes cpu | include CPU utilization")
    mem_output = net_connect.send_command("show memory statistics | include Processor")

    # استخراج درصد CPU ۵ دقیقه اخیر
    cpu_match = re.search(r"five minutes:\s*(\d+)%",cpu_output)
    cpu_usage = int(cpu_match.group(1)) if cpu_match else 0

    #استخراج میزان حافظه مصرف شده و آزاد
    mem_tokens = mem_output.split()
    if len(mem_tokens) >= 5:
        used_mem = int(mem_tokens[3])
        free_mem = int(mem_tokens[4])
        total_mem = used_mem + free_mem
        mem_usage_percent = round((used_mem / total_mem) * 100, 2)
    else:
        mem_usage_percent = 0.0

    return {
        "cpu_five_min_percent": cpu_usage,
        "memory_used_percent": mem_usage_percent
    }
def get_interfaces_status(net_connect):
    output = net_connect.send_command("show ip interface brief")
    interfaces = []

    for line in output.strip().split("\n")[1:]:
        parts = line.split()
        if len(parts) >= 6:
            interfaces.append({
                "interface": parts[0],
                "ip_address": parts[1],
                "status": parts[4],
                "protocol": parts[5]
            })
        return interfaces

def main():
    devices = load_devices()
    network_metrics = {}

    for device_info in devices:
        device = device_info.copy()

        hostname = device.pop("hostname", device["host"])
        device.pop("config_commands", None)

        print(f"[+] Getting metrics from {hostname} ({device['host']})...")

        try:
            net_connect = ConnectHandler(**device)

            resource_stats = parse_cpu_memory(net_connect)
            iface_stats = get_interfaces_status(net_connect)

            network_metrics[hostname] = {
                "ip": device["host"],
                "status": "ONLINE",
                "system_metrics": resource_stats,
                "interfaces": iface_stats
            }
            net_connect.disconnect()
            print(f"[✔] Successfully collected metrics for {hostname}")

        except Exception as e:
            print(f"[✘] Failed to query {hostname}: {e}")
            network_metrics[hostname] = {
                "ip": device["host"],
                "status": "OFFLINE",
                "error": str(e)
            }


    output_filename = "network_health_report.json"
    with open(output_filename, "w") as f:
        json.dump(network_metrics, f , indent=4)

    print(f"\n[✔] Health metrics stored in '{output_filename}'")

if __name__ == "__main__":
        main()