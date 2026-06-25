# /home/romain/Python/StationMeteo/services/scheduler_service.py
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from database.database import SessionLocal
from database.models import User
from services.meteosource_service import MeteosourceService

logger = logging.getLogger("weather_station")

# Dictionnaire en mémoire pour suivre l'activité des utilisateurs
# Clé : user_id, Valeur : datetime de la dernière activité (chargement de la page station)
ACTIVE_USERS = {}

scheduler = BackgroundScheduler()

def update_active_user(user_id: int):
    """Enregistre ou met à jour la dernière activité de l'utilisateur."""
    ACTIVE_USERS[user_id] = datetime.now()
    logger.debug(f"Activité enregistrée pour l'utilisateur ID: {user_id}")
    
    # Persister l'activité en base de données pour résister aux redémarrages de serveur
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.updated_at = datetime.now()
            db.commit()
            logger.debug(f"Activité persistée en base pour l'utilisateur {user.username}")
    except Exception as e:
        logger.error(f"Erreur lors de la persistance de l'activité utilisateur: {e}")
    finally:
        db.close()

def is_user_active(user_id: int) -> bool:
    """Vérifie si l'utilisateur est considéré comme actif (activité < 30 minutes)."""
    # On regarde en priorité le dictionnaire en mémoire
    last_activity = ACTIVE_USERS.get(user_id)
    if last_activity and (datetime.now() - last_activity < timedelta(minutes=30)):
        return True
        
    # Fallback sur la base de données en cas de redémarrage de serveur
    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.updated_at:
            return datetime.now() - user.updated_at < timedelta(minutes=30)
    except Exception:
        pass
    finally:
        db.close()
    return False

async def refresh_weather_for_active_users():
    """
    Tâche planifiée pour rafraîchir les données météo de tous les utilisateurs actifs.
    """
    logger.info("Début de la tâche planifiée de rafraîchissement météo...")
    db: Session = SessionLocal()
    try:
        # Un utilisateur est actif s'il a eu de l'activité il y a moins de 30 minutes
        # On interroge directement la base de données (résistant aux rechargements de serveur)
        thirty_minutes_ago = datetime.now() - timedelta(minutes=30)
        users = db.query(User).filter(
            User.is_active == True,
            User.updated_at >= thirty_minutes_ago,
            User.api_key.isnot(None)
        ).all()
        
        if not users:
            logger.info("Aucun utilisateur actif détecté dans la base de données. Pas de rafraîchissement nécessaire.")
            return

        for user in users:
            try:
                logger.info(f"Rafraîchissement automatique de la météo pour {user.username} (ID: {user.id})...")
                # L'appel à _fetch_from_api mettra à jour le cache en DB
                await MeteosourceService._fetch_from_api(user, db)
                logger.info(f"Météo rafraîchie avec succès pour {user.username}.")
            except Exception as e:
                logger.error(f"Erreur lors du rafraîchissement pour {user.username}: {e}")
                
    except Exception as e:
        logger.error(f"Erreur globale dans le job de rafraîchissement: {e}")
    finally:
        db.close()

def run_refresh_job_sync():
    """
    Enveloppe synchrone car APScheduler l'exécute dans un thread synchrone.
    Nous utilisons asyncio pour exécuter notre fonction asynchrone.
    """
    import asyncio
    try:
        # Récupérer la boucle d'événements courante ou en créer une nouvelle
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    if loop.is_running():
        # Si la boucle tourne déjà (ex: dans uvicorn), on planifie la tâche
        asyncio.ensure_future(refresh_weather_for_active_users())
    else:
        loop.run_until_complete(refresh_weather_for_active_users())

def start_scheduler():
    """Démarre le scheduler d'arrière-plan."""
    if not scheduler.running:
        # Exécuter la mise à jour toutes les 10 minutes, avec un premier lancement immédiat
        scheduler.add_job(
            run_refresh_job_sync,
            "interval",
            minutes=10,
            id="refresh_weather_job",
            replace_existing=True,
            next_run_time=datetime.now()
        )
        scheduler.start()
        logger.info("Scheduler de rafraîchissement météo démarré.")

def shutdown_scheduler():
    """Arrête proprement le scheduler."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler arrêté.")
