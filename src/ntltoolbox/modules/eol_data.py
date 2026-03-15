EOL_DATABASE = {
    "Ubuntu 18.04": "EOL",
    "Ubuntu 24.04": "Supporté",
    "Linux": "À vérifier",
    "Inconnu": "Inconnu"
}


def check_eol_status(os_name):
    return EOL_DATABASE.get(os_name, "Inconnu")

