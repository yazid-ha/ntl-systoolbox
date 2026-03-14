# NTL-SysToolbox

Outil CLI d’administration et d’audit d’infrastructure développé dans le cadre du projet MSPR.

## Fonctionnalités

1. Diagnostic infrastructure  
   - Test ping des machines
   - Vérification ports critiques

2. Sauvegarde WMS (SQL)  
   - Backup de la base MySQL
   - Génération automatique d’un fichier `.sql`

3. Export table (CSV)  
   - Export d’une table MySQL vers CSV

4. Audit d'obsolescence réseau  
   - Scan du réseau
   - Détection OS Linux via SSH
   - Identification des versions

5. Audit EOL (CSV)  
   - Analyse d’un inventaire CSV
   - Détection des systèmes en fin de vie
   - Génération de rapports

## Rapports générés

Dans le dossier `outputs/` :

- Rapport audit EOL CSV
- Rapport audit EOL JSON
- Backups SQL
- Exports CSV

## Installation

```bash
git clone <repo>
cd ntl-systoolbox
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
