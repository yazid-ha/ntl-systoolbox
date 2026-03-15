# Dossier Technique – NTL-SysToolbox

## 1. Contexte du projet

Dans un contexte d’administration système et réseau, les équipes IT doivent régulièrement effectuer des audits d’infrastructure afin d’identifier :

- les machines actives sur le réseau
- les systèmes d’exploitation utilisés
- les services exposés
- les systèmes obsolètes ou en fin de support

Ces opérations sont souvent réalisées manuellement avec plusieurs outils différents.

L’objectif de ce projet est de développer un **outil automatisé permettant de centraliser ces opérations d’audit**.

---

# 2. Objectifs du projet

Le projet NTL-SysToolbox vise à :

- automatiser l’audit d’infrastructure
- détecter les machines actives sur un réseau
- identifier les systèmes d’exploitation
- identifier les rôles serveurs
- détecter les ports ouverts
- vérifier le statut de support des OS
- générer des rapports exploitables

L’outil doit fonctionner sous **Linux et Windows**.

---

# 3. Architecture du projet

L’outil est développé en **Python** sous forme d’application CLI.

Structure du projet :


ntl-systoolbox
│
├── src
│ └── ntltoolbox
│ ├── main.py
│ ├── config.py
│ ├── exit_codes.py
│ │
│ └── modules
│ ├── diagnostic.py
│ ├── backup.py
│ ├── export_csv.py
│ ├── obsolescence_scan.py
│ ├── eol_audit.py
│ └── report_html.py
│
├── reports
├── outputs
├── docs
└── config.yaml


---

# 4. Technologies utilisées

Langage :

- Python 3

Bibliothèques Python :

- argparse
- json
- csv
- pathlib
- paramiko
- winrm

Outils externes :

- Nmap
- SSH
- WinRM

---

# 5. Fonctionnement général

L’outil propose deux modes d’utilisation :

### Mode interactif

Menu CLI :


1 Diagnostic infrastructure
2 Sauvegarde WMS
3 Export CSV
4 Audit obsolescence réseau
5 Audit EOL CSV
0 Quitter


### Mode direct

Exécution via ligne de commande :


ntltoolbox diagnostic
ntltoolbox scan
ntltoolbox report


---

# 6. Module Diagnostic

Ce module permet de récupérer les informations système des serveurs.

### Informations récupérées

Linux :

- version OS
- uptime
- charge CPU
- mémoire
- espace disque

Windows :

- version Windows
- uptime
- CPU
- RAM
- disque

Les résultats sont exportés en JSON.

---

# 7. Module Sauvegarde

Ce module permet :

- d’effectuer une sauvegarde de base MySQL
- de générer un fichier SQL horodaté

---

# 8. Module Export CSV

Permet d’exporter une table MySQL au format CSV.

Cela permet de récupérer rapidement des données exploitables.

---

# 9. Module Audit d’obsolescence

C’est le module principal du projet.

Fonctionnalités :

- scan réseau
- détection machines actives
- récupération hostname
- détection OS
- détection ports ouverts
- détection rôle serveur
- vérification statut EOL

---

# 10. Détection des rôles serveurs

Les rôles sont identifiés selon les ports ouverts :

| Ports | Rôle |
|------|------|
53 88 389 | Domain Controller |
3306 | MySQL Server |
80 443 | Web Server |
22 | Linux Server |

---

# 11. Audit d’obsolescence

L’outil compare les versions d’OS avec une base interne.

Exemple :

| OS | Statut |
|----|------|
Ubuntu 24.04 | Supporté |
Ubuntu 22.04 | Supporté |
Ubuntu 20.04 | Supporté |
Ubuntu 18.04 | EOL |

Windows Server :

| OS | Fin support |
|----|----|
Windows Server 2022 | 2031 |
Windows Server 2019 | 2029 |

---

# 12. Score sécurité

Un score sécurité global est calculé.

Règles :

- Supporté → 100
- Inconnu → 50
- EOL → 0

Exemple :


Score sécurité global : 62 / 100


---

# 13. Génération des rapports

Deux formats sont générés :

### JSON

Utilisé pour :

- stockage
- automatisation
- traitement ultérieur

### HTML

Rapport visuel contenant :

- réseau analysé
- machines détectées
- score sécurité
- tableau détaillé

---

# 14. Compatibilité

L’outil fonctionne sur :

Linux :

- Ubuntu
- Debian
- Kali

Windows :

- Windows 10
- Windows 11
- Windows Server

---

# 15. Limites

Certaines détections nécessitent :

- accès SSH
- accès WinRM
- privilèges administrateur

Sans ces accès, l’outil utilise une détection basée sur Nmap.

---

# 16. Améliorations possibles

Plusieurs évolutions sont possibles :

- détection des versions exactes de services
- génération d’un diagramme réseau
- intégration avec un SIEM
- export PDF
- interface web

---

# 17. Conclusion

NTL-SysToolbox permet d’automatiser l’audit d’une infrastructure informatique.

L’outil fournit :

- inventaire réseau
- audit d’obsolescence
- score sécurité
- génération de rapports

Il constitue une base solide pour des opérations d’audit et de supervision.
