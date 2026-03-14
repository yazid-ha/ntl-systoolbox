import paramiko


def detect_linux_version(ip, username, password):
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        client.connect(ip, username=username, password=password, timeout=5)

        stdin, stdout, stderr = client.exec_command("cat /etc/os-release")
        output = stdout.read().decode()
        client.close()

        # extraire VERSION_ID
        for line in output.splitlines():
            if "VERSION_ID" in line:
                return line.split("=")[1].replace('"', "")

    except Exception as e:
        return f"ERROR: {e}"


if __name__ == "__main__":
    ip = "192.168.10.21"
    username = "zizou"
    password = "123456789"

    result = detect_linux_version(ip, username, password)
    print(result)
