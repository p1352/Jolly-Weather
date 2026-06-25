# /home/romain/Python/StationMeteo/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Chemin de base du projet
BASE_DIR = Path(__file__).resolve().parent

# Chargement du fichier .env
# On tente plusieurs emplacements pour être robuste (O2switch, dev, etc.)
import logging
_config_logger = logging.getLogger("weather_station")

env_loaded = False
env_path = None
for candidate in [BASE_DIR / ".env", BASE_DIR.parent / ".env", Path.cwd() / ".env"]:
    if candidate.exists():
        env_loaded = load_dotenv(candidate)
        env_path = candidate
        break

if env_loaded:
    _config_logger.info(f"Fichier .env chargé : {env_path}")
elif env_path and env_path.exists():
    _config_logger.warning(f"Fichier .env présent mais non chargé (permissions ?) : {env_path}")
else:
    _config_logger.warning(f"Fichier .env introuvable dans les emplacements testés : {[str(c) for c in [BASE_DIR / '.env', BASE_DIR.parent / '.env', Path.cwd() / '.env']]}. Utilisation des valeurs par défaut.")

class Settings:
    # DEBUG doit être défini avant les vérifications de sécurité sur les clés
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "temporary-secret-key-for-weather-station-dev")
    # Une clé Fernet doit être une chaîne encodée en base64 de 32 octets.
    # Dans install.sh on génère une vraie clé, ici on fournit un fallback si nécessaire.
    FERNET_KEY: str = os.getenv("FERNET_KEY", "uqgQ8n-A656qfX9Xb-uV2G-gCsh3U6m21bW-O9G3Z-0=")
    
    # Vérification de sécurité : avertir si les clés par défaut sont utilisées en production
    if not DEBUG and SECRET_KEY in ("temporary-secret-key-for-weather-station-dev", "change-me-in-production"):
        _config_logger.warning(
            "SECRET_KEY par défaut détecté en production. Le fichier .env n'a probablement pas été chargé."
        )
    if not DEBUG and FERNET_KEY in ("uqgQ8n-A656qfX9Xb-uV2G-gCsh3U6m21bW-O9G3Z-0=", "change-me-in-production"):
        _config_logger.warning(
            "FERNET_KEY par défaut détecté en production. Le fichier .env n'a probablement pas été chargé."
        )
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'weather_station.db'}")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    
    # O2switch / Passenger : éventuel préfixe de montage (laisser vide par défaut)
    APP_ROOT_PATH: str = os.getenv("APP_ROOT_PATH", "")
    
    ALLOWED_ORIGINS: list[str] = [
        origin.strip() 
        for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost,http://127.0.0.1").split(",") 
        if origin.strip()
    ]

settings = Settings()
