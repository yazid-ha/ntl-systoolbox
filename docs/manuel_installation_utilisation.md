Manuel d'installation et d'utilisation – NTL-SysToolbox
1. Présentation

NTL-SysToolbox est un outil CLI d’administration et d’audit d’infrastructure développé en Python.

Il permet de :

diagnostiquer une infrastructure

sauvegarder une base MySQL

exporter une table en CSV

scanner un réseau

détecter les systèmes obsolètes

générer des rapports JSON et HTML

L’outil fonctionne sous Linux et Windows.

2. Prérequis

Avant l’installation, vérifier la présence des éléments suivants :

Python 3

pip

Git

nmap

accès réseau aux machines à auditer

accès SSH pour les machines Linux

accès WinRM pour les machines Windows

3. Installation
3.1 Cloner le projet
git clone <url_du_repo>
cd ntl-systoolbox
3.2 Créer l’environnement virtuel

Sous Linux :

python3 -m venv .venv
source .venv/bin/activate

Sous Windows :

python -m venv .venv
.venv\Scripts\activate
3.3 Installer les dépendances
pip install -r requirements.txt
4. Configuration

La configuration de l’outil se fait dans le fichier :

config.yaml

Exemple :

network_range: 192.168.10.0/24

mysql:
  host: 192.168.10.21
  user: wmsbackup
  password: "ROOTroot2025@"
  database: wms

linux_hosts:
  192.168.10.21:
    username: zizou
    password: "123456789"

windows_hosts:
  192.168.10.10:
    username: "administrateur@ntl.local"
    password: "ROOTroot2025@"
5. Lancement de l'outil
Mode interactif
python3 -m src.ntltoolbox

Un menu s’affiche :

1) Diagnostic infrastructure
2) Sauvegarde WMS (SQL)
3) Export table (CSV)
4) Audit d'obsolescence (scan réseau)
5) Audit EOL (analyse CSV)
0) Quitter
6. Mode direct (CLI)
Diagnostic infrastructure
python3 -m src.ntltoolbox diagnostic
Sauvegarde base MySQL
python3 -m src.ntltoolbox backup
Export table CSV
python3 -m src.ntltoolbox export
Scan réseau / audit obsolescence

Sous Linux :

sudo .venv/bin/python -m src.ntltoolbox scan 192.168.10.0/24

Sous Windows :

python -m src.ntltoolbox scan 192.168.10.0/24
7. Génération du rapport HTML

Après un scan réseau :

python3 -m src.ntltoolbox report

Cela génère un rapport HTML.

8. Fichiers générés

Les fichiers sont stockés dans :

Dossier reports/

diagnostic_YYYYMMDD_HHMM.json

network_scan_YYYYMMDD_HHMM.json

network_scan_YYYYMMDD_HHMM.html

Dossier outputs/

sauvegardes SQL

exports CSV

audits EOL

9. Exemple d'exécution
sudo .venv/bin/python -m src.ntltoolbox scan 192.168.10.0/24

Exemple de sortie :

Machine active: 192.168.10.10 → WIN-2DDGFGDAE98 → Microsoft Windows Server 2022 → rôle: Domain Controller → ports: 53,88,135,139,389,445,5985 → Supporté

Machine active: 192.168.10.21 → wms → Ubuntu 24.04 → rôle: MySQL Server → ports: 22,3306 → Supporté

Machine active: 192.168.10.40 → ubuntu → Ubuntu 18.04 → rôle: Linux Server → ports: 22 → EOL

Score sécurité global :

62 / 100
10. Limites

Certaines détections nécessitent :

accès SSH

accès WinRM

privilèges administrateur pour Nmap

Sans ces accès, l’outil peut fournir uniquement une détection partielle.

11. Conclusion

NTL-SysToolbox permet d’automatiser l’audit d’infrastructure informatique.

Il fournit :

inventaire réseau

détection OS

détection rôle serveur

audit d’obsolescence

score sécurité

rapports JSON et HTML

L’outil peut être utilisé pour des audits rapides ou pour de la supervision automatisée.
