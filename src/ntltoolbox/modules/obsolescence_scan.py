import subprocess
import json
import datetime
import ipaddress
import platform
import shutil
import socket
import warnings
import os

import winrm
import paramiko

from src.ntltoolbox.config import load_config

warnings.filterwarnings("ignore")


def ping_host(ip):
    system = platform.system().lower()

    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", "1000", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]

    try:
        subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return False


def get_hostname_dns(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return None


def nmap_scan(ip):
    nmap_path = shutil.which("nmap")

    if not nmap_path:
        return None, None, []

    try:
        result = subprocess.check_output(
            [
                nmap_path,
                "-O",
                "-Pn",
                "-p",
                "22,53,80,88,135,139,389,443,445,3306,5985",
                ip
            ],
            stderr=subprocess.DEVNULL
        ).decode(errors="ignore")

        hostname = None
        os_name = None
        ports = []

        for line in result.splitlines():
            if "Nmap scan report for" in line:
                part = line.split("for", 1)[1].strip()

                if "(" in part:
                    hostname = part.split("(", 1)[0].strip()
                elif part != ip:
                    hostname = part

            if "Windows" in line and not os_name:
                os_name = "Windows"

            if "Linux" in line and not os_name:
                os_name = "Linux"

            if "/tcp" in line and "open" in line:
                port = line.split("/")[0].strip()
                ports.append(port)

        return hostname, os_name, ports

    except Exception:
        return None, None, []


def detect_windows_info(ip, username, password):
    try:
        session = winrm.Session(
            f"http://{ip}:5985/wsman",
            auth=(username, password),
            transport="basic"
        )

        r1 = session.run_ps("hostname")
        hostname = r1.std_out.decode("cp1252", errors="ignore").strip()

        r2 = session.run_ps("(Get-CimInstance Win32_OperatingSystem).Caption")
        os_name = r2.std_out.decode("cp1252", errors="ignore").strip()

        return hostname or None, os_name or None

    except Exception:
        return None, None


def detect_linux_info(ip, username, password):
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        ssh.connect(ip, username=username, password=password, timeout=3)

        stdin, stdout, stderr = ssh.exec_command("hostname")
        hostname = stdout.read().decode().strip()

        stdin, stdout, stderr = ssh.exec_command(
            "grep '^VERSION_ID' /etc/os-release | cut -d '\"' -f2"
        )
        version = stdout.read().decode().strip()

        ssh.close()

        os_name = f"Ubuntu {version}" if version else "Linux"

        return hostname or None, os_name

    except Exception:
        return None, None


def detect_role(ports):
    ports = set(ports)

    if {"53", "88", "389", "445"}.issubset(ports):
        return "Domain Controller"

    if "3306" in ports:
        return "MySQL Server"

    if "80" in ports or "443" in ports:
        return "Web Server"

    if ports == {"22"}:
        return "Linux Server"

    if "5985" in ports:
        return "Windows Server"

    return "Serveur inconnu"


def get_eol_info(os_name):
    if not os_name:
        return "Inconnu", "Inconnue"

    if "Ubuntu 18.04" in os_name:
        return "EOL", "2023-05-31"

    if "Ubuntu 20.04" in os_name:
        return "Supporté", "2030-04-30"

    if "Ubuntu 22.04" in os_name:
        return "Supporté", "2032-04-30"

    if "Ubuntu 24.04" in os_name:
        return "Supporté", "2034-04-30"

    if "Windows Server 2022" in os_name:
        return "Supporté", "2031-10-14"

    if "Windows Server 2019" in os_name:
        return "Supporté", "2029-01-09"

    if "Windows Server 2016" in os_name:
        return "Supporté", "2027-01-12"

    return "Inconnu", "Inconnue"


def compute_security_score(report):
    if not report:
        return 0

    total = 0

    for _, info in report.items():
        status = info.get("status", "Inconnu")

        if status == "Supporté":
            total += 100
        elif status == "EOL":
            total += 0
        else:
            total += 50

    return int(total / len(report))


def run_obsolescence_scan(network):
    print("\nScan du réseau en cours...\n")

    if platform.system().lower() != "windows":
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            print("Erreur : ce scan nécessite sudo/root pour utiliser Nmap correctement.")
            return

    config = load_config()

    linux_hosts = config.get("linux_hosts", {})
    windows_hosts = config.get("windows_hosts", {})

    report = {}

    for ip in ipaddress.ip_network(network).hosts():
        ip = str(ip)

        if not ping_host(ip):
            continue

        hostname = None
        os_name = None
        open_ports = []

        if ip in windows_hosts:
            creds = windows_hosts[ip]
            hostname, os_name = detect_windows_info(
                ip,
                creds["username"],
                creds["password"]
            )

        elif ip in linux_hosts:
            creds = linux_hosts[ip]
            hostname, os_name = detect_linux_info(
                ip,
                creds["username"],
                creds["password"]
            )

        nmap_host, nmap_os, nmap_ports = nmap_scan(ip)

        if not hostname:
            hostname = nmap_host

        if not os_name:
            os_name = nmap_os

        open_ports = nmap_ports

        if not hostname:
            hostname = get_hostname_dns(ip)

        if not hostname:
            hostname = "Inconnu"

        if not os_name:
            os_name = "Inconnu"

        role = detect_role(open_ports)
        status, eol = get_eol_info(os_name)

        ports_str = ",".join(open_ports) if open_ports else "aucun"

        print(
            f"Machine active: {ip} "
            f"→ {hostname} "
            f"→ {os_name} "
            f"→ rôle: {role} "
            f"→ ports: {ports_str} "
            f"→ {status} ({eol})"
        )

        report[ip] = {
            "hostname": hostname,
            "os": os_name,
            "role": role,
            "ports": open_ports,
            "status": status,
            "eol": eol
        }

    score = compute_security_score(report)

    print(f"\nScore sécurité global : {score}/100")

    final_report = {
        "generated_at": datetime.datetime.now().isoformat(),
        "network": network,
        "security_score": score,
        "hosts": report
    }

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"reports/network_scan_{timestamp}.json"

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=4, ensure_ascii=False)

    print("\nRapport généré :", filename)
