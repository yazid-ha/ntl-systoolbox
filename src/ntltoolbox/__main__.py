from __future__ import annotations

import argparse
import os
import sys

from src.ntltoolbox.modules.diagnostic import run_diagnostic
from src.ntltoolbox.modules.backup import backup_wms
from src.ntltoolbox.modules.export_csv import export_table_csv
from src.ntltoolbox.modules.eol_audit import audit_csv
from src.ntltoolbox.modules.obsolescence_scan import run_obsolescence_scan
from src.ntltoolbox.modules.report_html import generate_latest_report
from src.ntltoolbox.config import load_config
from src.ntltoolbox.exit_codes import OK, WARNING, CRITICAL


def ensure_root() -> None:
    """
    Sous Linux/macOS, relance le programme avec sudo en mode module.
    Sous Windows, ne fait rien.
    """
    if os.name == "nt":
        return

    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print("Relancement avec privilèges sudo...\n")
        os.execvp(
            "sudo",
            ["sudo", sys.executable, "-m", "src.ntltoolbox", *sys.argv[1:]]
        )


def run_safe(function, *args) -> int:
    try:
        function(*args)
        return OK

    except KeyboardInterrupt:
        print("\nInterruption utilisateur.")
        return WARNING

    except Exception as e:
        print(f"\nErreur : {e}")
        return CRITICAL


def run_menu() -> int:
    ensure_root()

    while True:
        print("\n===== NTL-SysToolbox =====")
        print("1) Diagnostic infrastructure")
        print("2) Sauvegarde WMS (SQL)")
        print("3) Export table (CSV)")
        print("4) Audit d'obsolescence (scan réseau)")
        print("5) Audit EOL (analyse CSV)")
        print("6) Générer le rapport HTML du dernier scan")
        print("0) Quitter")

        choice = input("Choix: ").strip()

        if choice == "0":
            print("Bye.")
            return OK

        elif choice == "1":
            code = run_safe(run_diagnostic)

        elif choice == "2":
            code = run_safe(backup_wms)

        elif choice == "3":
            code = run_safe(export_table_csv)

        elif choice == "4":
            config = load_config()
            code = run_safe(run_obsolescence_scan, config["network_range"])

        elif choice == "5":
            file_path = input("Chemin du fichier CSV à analyser: ").strip()
            code = run_safe(audit_csv, file_path)

        elif choice == "6":
            code = run_safe(generate_latest_report)

        else:
            print("Choix invalide.")
            code = WARNING

        print(f"\nCode retour : {code}")
        input("\nAppuie sur Entrée pour revenir au menu...")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="ntltoolbox",
        description="NTL-SysToolbox - Outil CLI d'audit et d'exploitation"
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("menu", help="Lancer le mode interactif")
    subparsers.add_parser("diagnostic", help="Lancer le diagnostic infrastructure")
    subparsers.add_parser("backup", help="Lancer la sauvegarde WMS (SQL)")
    subparsers.add_parser("export", help="Exporter une table en CSV")
    subparsers.add_parser("report", help="Générer le rapport HTML du dernier scan")

    scan_parser = subparsers.add_parser(
        "scan",
        help="Lancer l'audit d'obsolescence réseau"
    )
    scan_parser.add_argument(
        "network",
        nargs="?",
        help="Réseau à scanner (ex: 192.168.10.0/24)"
    )

    eol_parser = subparsers.add_parser(
        "eol",
        help="Lancer l'audit EOL sur un fichier CSV"
    )
    eol_parser.add_argument(
        "file",
        nargs="?",
        help="Chemin du fichier CSV"
    )

    args = parser.parse_args()

    if args.command is None or args.command == "menu":
        return run_menu()

    elif args.command == "diagnostic":
        return run_safe(run_diagnostic)

    elif args.command == "backup":
        return run_safe(backup_wms)

    elif args.command == "export":
        return run_safe(export_table_csv)

    elif args.command == "scan":
        ensure_root()
        network = args.network
        if not network:
            config = load_config()
            network = config["network_range"]
        return run_safe(run_obsolescence_scan, network)

    elif args.command == "eol":
        if not args.file:
            print("Erreur : fichier CSV manquant.")
            return CRITICAL
        return run_safe(audit_csv, args.file)

    elif args.command == "report":
        return run_safe(generate_latest_report)

    return WARNING


if __name__ == "__main__":
    sys.exit(main())
