import subprocess
import socket

from src.ntltoolbox.modules.os_detect import detect_linux_version
from src.ntltoolbox.modules.eol_data import EOL_DATABASE
from src.ntltoolbox.modules.hosts import LINUX_HOSTS


def ping(ip):
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "1", ip],
            stdout=subprocess.DEVNULL
        )
        return result.returncode == 0
    except:
        return False


def check_port(ip, port):
    try:
        sock = socket.socket()
        sock.settimeout(1)
        sock.connect((ip, port))
        sock.close()
        return True
    except:
        return False


def scan_network():

    base_ip = "192.168.10."

    print("\nScan du réseau en cours...\n")

    for i in range(1, 254):

        ip = base_ip + str(i)

        if ping(ip):

            # Contrôleur de domaine
            if ip == "192.168.10.10":
                print(f"Machine active: {ip} → Windows probable → Supporté")
                continue

            # Linux via SSH
            if check_port(ip, 22):

                host_info = LINUX_HOSTS.get(ip)

                if host_info:

                    try:
                        version = detect_linux_version(
                            ip,
                            host_info["username"],
                            host_info["password"]
                        )

                        status = EOL_DATABASE.get(version, "Inconnu")

                        print(f"Machine active: {ip} → Ubuntu {version} → {status}")

                    except Exception as e:
                        print(f"Machine active: {ip} → Linux détecté → erreur SSH")

                else:
                    print(f"Machine active: {ip} → Linux détecté → accès inconnu")

            else:
                print(f"Machine active: {ip} → Machine active mais SSH fermé")
