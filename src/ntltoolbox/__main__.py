from __future__ import annotations

from src.ntltoolbox.modules.diagnostic import run_diagnostic
from src.ntltoolbox.modules.backup import backup_wms
from src.ntltoolbox.modules.export_csv import export_table_csv
from src.ntltoolbox.modules.network_scan import scan_network
from src.ntltoolbox.modules.eol_audit import audit_csv


def main() -> int:

    while True:

        print("\n===== NTL-SysToolbox =====")
        print("1) Diagnostic infrastructure")
        print("2) Sauvegarde WMS (SQL)")
        print("3) Export table (CSV)")
        print("4) Audit d'obsolescence (scan réseau)")
        print("5) Audit EOL (analyse CSV)")
        print("0) Quitter")

        choice = input("Choix: ").strip()

        if choice == "0":
            print("Bye.")
            return 0

        elif choice == "1":
            run_diagnostic()

        elif choice == "2":
            backup_wms()

        elif choice == "3":
            export_table_csv()

        elif choice == "4":
            scan_network()

        elif choice == "5":
            file_path = input("Chemin du fichier CSV à analyser: ").strip()
            audit_csv(file_path)

        else:
            print("Choix invalide.")


if __name__ == "__main__":
    raise SystemExit(main())
