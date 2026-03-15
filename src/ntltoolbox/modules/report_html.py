import json
from pathlib import Path


def generate_html_report(json_file):
    json_path = Path(json_file)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    generated_at = data.get("generated_at", "Inconnue")
    network = data.get("network", "Inconnu")
    security_score = data.get("security_score", 0)
    hosts = data.get("hosts", {})

    host_count = len(hosts)

    if security_score >= 80:
        score_color = "green"
    elif security_score >= 50:
        score_color = "orange"
    else:
        score_color = "red"

    html = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Rapport d'audit d'obsolescence</title>

<style>

body {{
    font-family: Arial, sans-serif;
    margin: 40px;
    background: #f5f5f5;
}}

h1 {{
    color: #222;
}}

.summary {{
    background: white;
    border: 1px solid #ddd;
    padding: 20px;
    margin-bottom: 25px;
}}

.score {{
    font-size: 22px;
    font-weight: bold;
}}

table {{
    border-collapse: collapse;
    width: 100%;
    background: white;
}}

th, td {{
    border: 1px solid #ccc;
    padding: 10px;
    text-align: left;
}}

th {{
    background: #333;
    color: white;
}}

tr.eol {{
    background: #ffd6d6;
}}

tr.supported {{
    background: #d9fdd3;
}}

tr.unknown {{
    background: #fff3cd;
}}

</style>
</head>

<body>

<h1>Rapport d'audit d'obsolescence</h1>

<div class="summary">
<p><strong>Réseau analysé :</strong> {network}</p>
<p><strong>Date de génération :</strong> {generated_at}</p>
<p><strong>Machines détectées :</strong> {host_count}</p>

<p class="score">
<strong>Score sécurité global :</strong>
<span style="color:{score_color}">{security_score}/100</span>
</p>

</div>

<table>

<tr>
<th>IP</th>
<th>Hostname</th>
<th>OS</th>
<th>Rôle</th>
<th>Ports</th>
<th>Statut</th>
<th>Date EOL</th>
</tr>
"""

    for ip, info in hosts.items():

        status = info.get("status", "Inconnu")

        css_class = "unknown"

        if status == "EOL":
            css_class = "eol"

        elif status == "Supporté":
            css_class = "supported"

        ports = ", ".join(info.get("ports", []))

        html += f"""
<tr class="{css_class}">
<td>{ip}</td>
<td>{info.get("hostname", "Inconnu")}</td>
<td>{info.get("os", "Inconnu")}</td>
<td>{info.get("role", "Inconnu")}</td>
<td>{ports}</td>
<td>{status}</td>
<td>{info.get("eol", "Inconnue")}</td>
</tr>
"""

    html += """
</table>

</body>
</html>
"""

    output_file = json_path.with_suffix(".html")

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print("Rapport HTML généré :", output_file)


def generate_latest_report():

    reports_dir = Path("reports")

    scans = sorted(
        reports_dir.glob("network_scan_*.json"),
        reverse=True
    )

    if not scans:
        print("Aucun scan trouvé.")
        return

    latest = scans[0]

    print("Dernier scan trouvé :", latest)

    generate_html_report(latest)
