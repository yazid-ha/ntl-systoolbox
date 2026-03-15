import subprocess
import socket
import paramiko
import winrm
import json
import datetime
import platform

from src.ntltoolbox.config import load_config


def ping_host(ip):
    try:
        result = subprocess.run(
            ["ping", "-c", "1", ip],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return result.returncode == 0
    except:
        return False


def check_port(ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        sock.connect((ip, port))
        sock.close()
        return True
    except:
        return False


def linux_system_info(ip, username, password):
    data = {}

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    ssh.connect(ip, username=username, password=password, timeout=5)

    cmds = {
        "os": "cat /etc/os-release | grep PRETTY_NAME",
        "uptime": "uptime -p",
        "cpu_load": "uptime",
        "ram": "free -h",
        "disk": "df -h /"
    }

    for key, cmd in cmds.items():
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode().strip()
        data[key] = output

    ssh.close()

    return data


def windows_system_info(ip, username, password):
    data = {}

    session = winrm.Session(
        f"http://{ip}:5985/wsman",
        auth=(username, password),
        transport="basic"
    )

    cmds = {
        "os": "(Get-CimInstance Win32_OperatingSystem).Caption",
        "uptime": "(Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime",
        "cpu": "(Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average",
        "ram": '$os=Get-CimInstance Win32_OperatingSystem; "TotalMB=$([math]::Round($os.TotalVisibleMemorySize/1024,2)) FreeMB=$([math]::Round($os.FreePhysicalMemory/1024,2))"',
        "disk": 'Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | Select DeviceID,Size,FreeSpace'
    }

    for key, cmd in cmds.items():
        r = session.run_ps(cmd)
        data[key] = r.std_out.decode("cp1252", errors="ignore").strip()

    return data


def run_diagnostic():

    config = load_config()
    linux_hosts = config.get("linux_hosts", {})
    windows_hosts = config.get("windows_hosts", {})

    targets = [
        {"name": "DC01", "ip": "192.168.10.10", "ports": [53, 389, 88]},
        {"name": "WMS-DB", "ip": "192.168.10.21", "ports": [3306]},
        {"name": "IPBX", "ip": "192.168.10.40", "ports": [22]},
    ]

    report = {}

    for t in targets:

        ip = t["ip"]
        name = t["name"]

        print(f"\n--- {name} ({ip}) ---")

        host_data = {}

        if ping_host(ip):
            print("Ping: OK")
            host_data["ping"] = True
        else:
            print("Ping: FAIL")
            host_data["ping"] = False

        ports_data = {}

        for port in t["ports"]:
            status = check_port(ip, port)

            if status:
                print(f"Port {port}: OPEN")
            else:
                print(f"Port {port}: CLOSED")

            ports_data[port] = status

        host_data["ports"] = ports_data

        if ip in linux_hosts:
            creds = linux_hosts[ip]

            print("\n--- Diagnostic système Linux ---")

            data = linux_system_info(
                ip,
                creds["username"],
                creds["password"]
            )

            for k, v in data.items():
                print(f"{k.upper()}: {v}")

            host_data["system"] = data

        if ip in windows_hosts:
            creds = windows_hosts[ip]

            print("\n--- Diagnostic système Windows ---")

            data = windows_system_info(
                ip,
                creds["username"],
                creds["password"]
            )

            for k, v in data.items():
                print(f"{k.upper()}: {v}")

            host_data["system"] = data

        report[name] = host_data

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")

    filename = f"reports/diagnostic_{timestamp}.json"

    with open(filename, "w") as f:
        json.dump(report, f, indent=4)

    print("\nRapport généré :", filename)
