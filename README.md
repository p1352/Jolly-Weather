# 📡 Jelly Wireless Weather Station (Station Météo Dynamique)

Une application web complète, moderne et dynamique de station météo numérique, inspirée du design rétro-futuriste des stations météo **Jelly Wireless Weather Station**. L'interface est optimisée en plein écran pour un affichage continu sur tablette Android ou smartphone dédié.

---

## 🎨 Caractéristiques & Design
- **Dark LCD Theme** : Fond noir profond (`#000000`) avec typographies numériques de style LCD rétro et lueurs néon vibrantes (jaune pour les températures, bleu pour l'humidité, vert pour le vent et orange pour la pluie/les alertes).
- **Layout Plein Écran (CSS Grid)** : Une interface découpée en 3 colonnes de panneaux avec une barre de prévisions horaires défilante en bas.
- **Rose des Vents interactive (Canvas HTML5)** : Dessin et rotation fluides en temps réel de l'aiguille de direction du vent.
- **Icônes météo animées** : Intégration d'icônes SVG dessinées sur mesure et animées en pur CSS (soleil qui tourne, pluie qui tombe, éclair clignotant, neige, etc.).
- **Mode Tablette d'affichage permanent** : Support de l'**API Wake Lock** pour empêcher l'écran de la tablette Android de se verrouiller ou de s'éteindre.
- **Temps réel et Push Instantané (SSE)** : Utilisation des **Server-Sent Events (SSE)** côté serveur pour pousser instantanément les mises à jour météo de l'API vers l'écran de la station toutes les 10 minutes (ou lors d'un rafraîchissement manuel). Polling de repli automatique en cas d'incompatibilité réseau.

---

## 🛠 Stack Technique
- **Backend** : Python 3.11+ avec **FastAPI**
- **Frontend** : HTML5, CSS3, JavaScript Vanilla (Aucun framework JS externe pour garantir légèreté et performances)
- **Base de données** : **SQLite** avec l'ORM **SQLAlchemy 2.0+** (pour la gestion des comptes utilisateurs, sessions révocables et cache météo)
- **Sécurité** :
  - Authentification par jetons **JWT** stockés dans des cookies de session hautement sécurisés `HttpOnly` + `SameSite=Strict`.
  - Hachage sécurisé des mots de passe avec **passlib [bcrypt]**.
  - Clé d'API externe **chiffrée en AES-256 (Fernet / Cryptography)** en base de données.
  - Protection contre les attaques de force brute (**Rate Limiting** de 5 connexions max par IP / 15 min).
  - En-têtes de sécurité renforcés (X-Frame-Options, X-Content-Type-Options, Content Security Policy stricte).
- **Appels API externes** : Client asynchrone **httpx**
- **Planificateur** : **APScheduler** pour la mise à jour asynchrone en tâche de fond du cache météo des utilisateurs actifs (définis par une activité de chargement de page inférieure à 30 minutes).

---

## 📂 Structure du Projet
```text
weather_station/
├── main.py                          # Application principale FastAPI & Routes des pages HTML
├── config.py                        # Fichier de chargement des configurations (.env)
├── requirements.txt                 # Dépendances Python requises
├── .env.example                     # Modèle de variables d'environnement
├── database/
│   ├── __init__.py
│   ├── models.py                    # Modèles de base de données (User, UserSession, WeatherCache)
│   └── database.py                  # Initialisation de la DB SQLite et de la session SQLAlchemy
├── routers/
│   ├── __init__.py
│   ├── auth.py                      # Routes d'authentification (Register, Login, Refresh, Logout)
│   ├── weather.py                   # Routes météo (JSON, Search autocomplete, SSE Stream, Refresh)
│   └── user.py                      # Routes utilisateur et paramètres (Settings, API-key, GPS Location)
├── services/
│   ├── __init__.py
│   ├── meteosource_service.py       # Client d'API de meteosource.com avec gestion de cache & quota
│   ├── translation_service.py       # Dictionnaire de traduction FR (météo, vent Beaufort, confort)
│   └── scheduler_service.py         # Planificateur APScheduler de tâches en arrière-plan
├── schemas/
│   ├── __init__.py
│   ├── user.py                      # Schémas de validation Pydantic utilisateur
│   └── weather.py                   # Schémas de validation Pydantic météo
├── static/
│   ├── css/
│   │   └── station.css              # Feuille de style complète dark LCD responsive
│   └── js/
│       └── station.js               # Code dynamique (Horloge, Canvas rose des vents, SSE, Wake Lock)
├── templates/
│   ├── base.html                    # Squelette de base Jinja2
│   ├── station.html                 # Tableau de bord principal plein écran
│   ├── login.html                   # Page de connexion
│   ├── register.html                # Page d'inscription
│   └── settings.html                # Page de configuration du compte, clé API et ville GPS (Leaflet Map)
├── install.sh                       # Script bash d'installation automatique pour Debian 13
├── weather-station.service          # Fichier d'unité systemd pour le déploiement de production
└── nginx.conf                       # Configuration du serveur proxy inverse Nginx
```

---

## 🚀 Installation de Développement

1. Clonez ou déposez le dossier de l'application sur votre machine locale ou serveur Debian 13.
2. Rendez le script d'installation exécutable et lancez-le :
   ```bash
   chmod +x install.sh
   ./install.sh
   ```
   *Ce script va créer l'environnement virtuel `.venv`, installer les paquets de `requirements.txt`, générer un fichier `.env` avec des clés de hachage et de chiffrement uniques et sécurisées, et enfin initialiser la base de données.*

3. Lancez le serveur de développement Uvicorn :
   ```bash
   source venv/bin/activate
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. Ouvrez votre navigateur sur `http://localhost:8000`. Inscrivez-vous, puis configurez votre clé API meteosource et votre ville dans l'écran des paramètres.

---

## 🌐 Déploiement en Production (Debian 13 + systemd + Nginx)

### 1. Installation de l'application
Déplacez le dossier de votre projet dans le répertoire standardisé `/opt/weather_station` et exécutez `install.sh`. S'assurer que le propriétaire du dossier est l'utilisateur de serveur web `www-data` :
```bash
sudo mv StationMeteo /opt/weather_station
sudo chown -R www-data:www-data /opt/weather_station
```

### 2. Configuration du Service systemd
Copiez le fichier de service systemd fourni vers le répertoire système, puis activez et démarrez le service :
```bash
sudo cp /opt/weather_station/weather-station.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable weather-station.service
sudo systemctl start weather-station.service
```
*Vérifiez le statut avec : `sudo systemctl status weather-station.service`*

### 3. Configuration du Proxy Inverse Nginx
Installez Nginx et configurez le bloc serveur en remplaçant la configuration par défaut avec celle fournie dans `nginx.conf` :
```bash
sudo apt update && sudo apt install nginx
sudo cp /opt/weather_station/nginx.conf /etc/nginx/sites-available/weather_station
sudo ln -s /etc/nginx/sites-available/weather_station /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default  # Facultatif
sudo nginx -t  # Tester la configuration
sudo systemctl restart nginx
```
*Note importante : La directive `proxy_buffering off;` présente dans le fichier `nginx.conf` est indispensable pour empêcher Nginx de mettre en cache les flux de streaming Server-Sent Events (SSE).*

---

## 🌐 Déploiement sur O2switch (hébergement mutualisé cPanel + Phusion Passenger)

L'application est compatible avec l'hébergement mutualisé O2switch grâce au fichier `passenger_wsgi.py` fourni.

### 1. Transfert des fichiers
Transférez l'ensemble du projet sur votre espace O2switch (par FTP/SFTP ou via le gestionnaire de fichiers cPanel), dans le répertoire correspondant à votre domaine ou sous-domaine.

### 2. Créer l'application Python dans cPanel
1. Connectez-vous à cPanel.
2. Ouvrez **Setup Python App**.
3. Créez une application Python avec la version **3.9, 3.10 ou 3.11**.
4. Sélectionnez le répertoire de l'application (ex: `public_html/station` ou la racine du sous-domaine).
5. Définissez le **Application startup file** sur : `passenger_wsgi.py`.
6. Enregistrez et cliquez sur **Restart**.

### 3. Installer les dépendances
En SSH, placez-vous dans le répertoire de l'application et exécutez :
```bash
chmod +x install_o2switch.sh
./install_o2switch.sh
```
Ce script crée l'environnement virtuel, installe les dépendances et génère le fichier `.env`.

### 4. Configuration du fichier `.env`
Vérifiez que le fichier `.env` contient un chemin absolu pour la base de données SQLite, accessible en écriture :
```bash
DATABASE_URL=sqlite:///home/votreuser/votre_repertoire/weather_station.db
```

### 5. Fichier `.htaccess`
Le fichier `.htaccess` fourni est déjà configuré pour Passenger. Assurez-vous qu'il est présent à la racine publique de l'application.

### 6. Limites de l'hébergement mutualisé
- **Server-Sent Events (SSE)** : O2switch/Passenger ne gère pas les connexions longues ASGI. Le frontend détecte automatiquement l'absence de messages SSE et bascule sur un **polling toutes les 5 minutes** après 30 secondes.
- **Wake Lock** : fonctionne uniquement sur les navigateurs compatibles (Android/tablette).

---

## 🔒 Confidentialité des données & API Meteosource.com
L'application a été conçue pour respecter strictement les conditions d'utilisation de **meteosource.com** :
- **Clé API Chiffrée** : Votre clé API personnelle est chiffrée avec le protocole AES-256 (via Fernet) côté serveur. Elle n'est jamais exposée ni envoyée au frontend.
- **Cache Intelligent de 10 minutes** : Pour respecter les quotas d'appel et les rate limits de l'API, les données sont stockées en cache SQLite par section avec un horodatage d'expiration. Aucune requête API externe n'est effectuée si le cache a moins de 10 minutes.
- **Mode Hors-ligne (Fallback)** : Si le service de meteosource.com est inaccessible ou si le quota est dépassé, la station continuera d'afficher les dernières données connues du cache avec un indicateur clignotant rouge/orange `"DONNÉES EN CACHE"`.
- **Système de Quota** : Vos appels restants et limites d'API sont affichés en temps réel au bas de l'écran des paramètres.

---

## 📢 Attribution Obligatoire
Conformément aux conditions générales d'utilisation de Meteosource, l'attribution obligatoire est affichée de manière claire et cliquable au bas de l'interface de la station météo et sur la page des paramètres :
**"Données météo fournies par meteosource.com"**
Lien : [https://www.meteosource.com](https://www.meteosource.com)
