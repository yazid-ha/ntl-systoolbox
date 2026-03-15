import subprocess
import socket
from src.ntltoolbox.config import load_config
from src.ntltoolbox.modules.eol_data import check_eol_status
from src.ntltoolbox.modules.os_detect import detect_linux_version


def scan_network():
    config = load_config()
    network = config["network_range"]

    print("\nScan du réseau en cours...\n")

    cmd = ["nmap", "-sn", network]
    result = subprocess.run(cmd, capture_output=True, text=True)

    hosts = []

    for line in result.stdout.splitlines():
        if "Nmap scan report for" in line:
            raw = line.split()[-1]
            ip = raw.strip("()")
            hosts.append(ip)

    local_ip = socket.gethostbyname(socket.gethostname())

    for ip in hosts:
        if ip == local_ip:
            continue

        os_name = detect_os(ip, config)
        status = check_eol_status(os_name)

        print(f"Machine active: {ip} → {os_name} → {status}")


def detect_os(ip, config):
    cmd = ["nmap", "-O", ip]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout

    if "Windows" in output:
        return "Windows"

    if "Linux" in output:
        linux_hosts = config.get("linux_hosts", {})

        if ip in linux_hosts:
            host_conf = linux_hosts[ip]

            try:
                version = detect_linux_version(
                    ip,
                    host_conf["username"],
                    host_conf["password"]
                )
                return f"Ubuntu {version}"
            except Exception:
                return "Linux"

        return "Linux"

    return "Inconnu"
