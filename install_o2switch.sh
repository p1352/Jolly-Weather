#!/bin/bash
# install_o2switch.sh
# Script d'aide au déploiement sur O2switch (hébergement mutualisé cPanel + Phusion Passenger)
# Ce script est à exécuter en SSH sur le serveur O2switch, depuis le répertoire de l'application.

set -e

echo "=========================================================="
echo "  INSTALLATION O2SWITCH - JELLY WIRELESS WEATHER STATION"
echo "=========================================================="

# Vérifier que python3 est présent
if ! command -v python3 &> /dev/null; then
    echo "Erreur : Python3 n'est pas disponible. O2switch fournit Python via 'Setup Python App' dans cPanel."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python détecté : $PYTHON_VERSION"

# Créer un environnement virtuel local
if [ ! -d "venv" ]; then
    echo "1. Création de l'environnement virtuel venv..."
    python3 -m venv venv
fi

echo "2. Activation de l'environnement virtuel..."
source venv/bin/activate

echo "3. Mise à jour de pip et installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

# Génération des clés secrètes si le .env n'existe pas
if [ ! -f ".env" ]; then
    echo "4. Génération du fichier .env..."
    SECRET_KEY_GEN=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    FERNET_KEY_GEN=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
    
    # Déterminer le répertoire absolu pour la base de données
    APP_DIR=$(pwd)
    
    cat << EOF > .env
SECRET_KEY=${SECRET_KEY_GEN}
FERNET_KEY=${FERNET_KEY_GEN}
DATABASE_URL=sqlite:///${APP_DIR}/weather_station.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=False
APP_ROOT_PATH=
ALLOWED_ORIGINS=http://localhost,http://127.0.0.1
EOF
    echo "-> Fichier .env généré avec succès."
else
    echo "4. Fichier .env existant - conservation."
fi

# Initialisation de la base de données
echo "5. Initialisation de la base de données SQLite..."
python3 -c "
import sys
sys.path.append('.')
from database.database import init_db
init_db()
"

echo "----------------------------------------------------------"
echo "  INSTALLATION TERMINÉE"
echo "----------------------------------------------------------"
echo "Étapes suivantes :"
echo "1. Dans cPanel, ouvrez 'Setup Python App' et créez une application."
echo "2. Pointez le répertoire de l'application vers : $(pwd)"
echo "3. Définissez 'Application startup file' sur : passenger_wsgi.py"
echo "4. Assurez-vous que le .env contient les bonnes variables."
echo "5. Vérifiez que le fichier .htaccess est présent à la racine publique."
echo "6. Redémarrez l'application Python depuis cPanel."
echo "----------------------------------------------------------"
echo "Note : Les Server-Sent Events (SSE) sont désactivés par défaut sur O2switch."
echo "L'application bascule automatiquement sur le polling toutes les 5 minutes."
echo "----------------------------------------------------------"
