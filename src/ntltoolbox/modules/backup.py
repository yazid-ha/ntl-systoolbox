import subprocess
from datetime import datetime
from pathlib import Path


def backup_wms():
    # dossier de sortie
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    # date du backup
    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # nom du fichier
    backup_file = output_dir / f"wms_backup_{date_str}.sql"

    # commande mysqldump
    command = [
        "mysqldump",
	"--no-tablespaces",
        "-h", "192.168.10.21",
        "-u", "wmsbackup",
        "-pROOTroot2025@",
        "wms"
    ]

    with open(backup_file, "w") as f:
        subprocess.run(command, stdout=f)

    print(f"Backup créé : {backup_file}")
