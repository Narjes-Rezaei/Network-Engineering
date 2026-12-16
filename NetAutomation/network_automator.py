import json
import os
from datetime import datetime
from netmiko import ConnectHandler

# ساخت پوشه پشتیبان گیری در صورت عدم وجود
BACKUP_DIR = "backups"
if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

def load_devices(file_path="devices.json"):
    #خواندن از فایل json
    with open(file_path, "r") as f:
        return json.load(f)


def backup_config(net_connect, hostname):
    print(f"[+] Getting running-config backup for {hostname}....")
    running_config = net_connect.send_command("show running-config")

    #ساخت نام فایل براساس تاریخ و  اسم دستگاه
    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"{BACKUP_DIR}/{hostname}_backup_{date_str}.txt"

    with open(filename, "w") as f:
        f.write(running_config)

    print(f"[✔] Backup saved successfully to: {filename}")

def apply_configuration(net_connect, config_commands):
    print("[+] Applying configuration commands...")
    output = net_connect.send_config_set(config_commands)
    return output

def save_configuration(net_connect):
    #ذخیره‌سازی کانفیگ در startup-config
    print("[+] Saving configuration (write memory)...")
    save_output = net_connect.save_config()
    print("[✔] Configuration saved successfully to startup-config.")
    return save_output

def main():
    devices = load_devices()

    

    for device_info in devices:
        device = device_info.copy()

        hostname = device.pop("hostname", device["host"])
        config_commands = device.pop("config_commands",[])

        print(f"\n=============================")
        print(f"[+] Connecting to {hostname} ({device['host']})...")
        print(f"===============================")

        try:
            net_connect = ConnectHandler(**device)

            #گرفتن پشتیبان قبل از اعمال تغییرات
            backup_config(net_connect, hostname)

            # اعمال پیکربندی
            if config_commands:
                config_result = apply_configuration(net_connect, config_commands)
                print(config_result)

                # ذخیره‌سازی کانفیگ روی startup-config
                save_configuration(net_connect)
            else:
                print("[!] No custom configuration commands provided for this device.")
            
            net_connect.disconnect()
            print(f"[✔] Finished processing {hostname}")

        except Exception as e:
            print(f"[✘] Failed to process {hostname}. Error: {e}")

if __name__ == "__main__":
    main()