import csv
import pymysql
from pathlib import Path
from datetime import datetime


def export_table_csv():
    table_name = input("Nom de la table à exporter: ").strip()

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_file = output_dir / f"{table_name}_{date_str}.csv"

    connection = pymysql.connect(
        host="192.168.10.21",
        user="wmsbackup",
        password="ROOTroot2025@",
        database="wms"
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)

        print(f"Export CSV créé : {output_file}")

    finally:
        connection.close()
