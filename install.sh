#!/bin/bash
# /home/romain/Python/StationMeteo/install.sh
# Script d'installation automatique pour la station météo sous Debian 13

set -e

echo "=========================================================="
echo "  INSTALLATION DE LA JELLY WIRELESS WEATHER STATION"
echo "=========================================================="

# Vérification que Python 3 est présent
if ! command -v python3 &> /dev/null; then
    echo "Erreur : Python3 n'est pas installé sur ce système."
    echo "Installez-le avec : sudo apt update && sudo apt install python3 python3-venv python3-pip"
    exit 1
fi

# Création de l'environnement virtuel venv
echo "1. Création de l'environnement virtuel venv..."
python3 -m venv venv

# Activation de l'environnement virtuel
echo "2. Activation de l'environnement virtuel..."
source venv/bin/activate

# Mise à jour de pip et installation des dépendances
echo "3. Installation des dépendances depuis requirements.txt..."
pip install --upgrade pip
pip install -r requirements.txt

# Génération des clés secrètes et création du fichier .env
echo "4. Génération du fichier de configuration .env..."
SECRET_KEY_GEN=$(python3 -c "import secrets; print(secrets.token_hex(32))")
FERNET_KEY_GEN=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")

# Écriture dans le fichier .env
cat << EOF > .env
SECRET_KEY=${SECRET_KEY_GEN}
FERNET_KEY=${FERNET_KEY_GEN}
DATABASE_URL=sqlite:///./weather_station.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=False
ALLOWED_ORIGINS=http://localhost,http://127.0.0.1,http://192.168.1.100
EOF

echo "-> Fichier .env généré avec succès avec des clés uniques chiffrées."

# Initialisation de la base de données SQLite
echo "5. Initialisation des tables de la base de données..."
python3 -c "
import sys
sys.path.append('.')
from database.database import init_db
init_db()
"

echo "----------------------------------------------------------"
echo "  INSTALLATION TERMINÉE AVEC SUCCÈS !"
echo "----------------------------------------------------------"
echo "Pour lancer le serveur de développement :"
echo "  source venv/bin/activate"
echo "  uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
echo "----------------------------------------------------------"
