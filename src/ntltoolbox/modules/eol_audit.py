import csv
import json
from datetime import datetime
from pathlib import Path

from src.ntltoolbox.modules.eol_data import EOL_DATABASE


def audit_csv(file_path):
    rows_out = []

    total = 0
    supported = 0
    eol = 0
    unknown = 0

    with open(file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        print("\nRésultat Audit EOL\n")

        for row in reader:
            ip = row["ip"]
            os_name = row["os"]
            version = row["version"]

            status = EOL_DATABASE.get(version, "Inconnu")

            total += 1

            if status == "Supporté":
                supported += 1
            elif status == "EOL":
                eol += 1
            else:
                unknown += 1

            print(f"{ip} → {os_name} {version} → {status}")

            rows_out.append({
                "ip": ip,
                "os": os_name,
                "version": version,
                "status": status
            })

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    csv_file = output_dir / f"eol_report_{date_str}.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["ip", "os", "version", "status"])
        writer.writeheader()
        writer.writerows(rows_out)

    print(f"\nRapport CSV créé : {csv_file}")

    json_file = output_dir / f"eol_report_{date_str}.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(rows_out, f, indent=4, ensure_ascii=False)

    print(f"Rapport JSON créé : {json_file}")

    score = int((supported / total) * 100) if total > 0 else 0

    print("\nRésumé de l'audit")
    print(f"Machines analysées : {total}")
    print(f"Supportées : {supported}")
    print(f"EOL : {eol}")
    print(f"Inconnu : {unknown}")
    print(f"Score sécurité : {score}%")
