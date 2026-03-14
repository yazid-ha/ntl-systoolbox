import subprocess
import socket


def ping_host(ip):
    try:
        result = subprocess.run(
            ["ping", "-c", "1", ip],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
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


def run_diagnostic():
    targets = [
        {"name": "DC01", "ip": "192.168.10.10", "ports": [53, 389, 88]},
        {"name": "WMS-DB", "ip": "192.168.10.21", "ports": [3306]},
        {"name": "IPBX", "ip": "192.168.10.40", "ports": [22]},
    ]

    for t in targets:
        ip = t["ip"]
        name = t["name"]

        print(f"\n--- {name} ({ip}) ---")

        if ping_host(ip):
            print("Ping: OK")
        else:
            print("Ping: FAIL")

        for port in t["ports"]:
            if check_port(ip, port):
                print(f"Port {port}: OPEN")
            else:
                print(f"Port {port}: CLOSED")
