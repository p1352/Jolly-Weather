# /home/romain/Python/StationMeteo/routers/weather.py
import asyncio
import json
import logging
import httpx
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import User, WeatherCache
from routers.auth import get_current_user
from services.meteosource_service import MeteosourceService, decrypt_api_key
from services.translation_service import (
    translate_condition,
    translate_wind_direction,
    get_wind_class,
    get_comfort_level,
    format_date_fr,
    format_time_fr
)
from services.scheduler_service import update_active_user

logger = logging.getLogger("weather_station")

router = APIRouter(prefix="/weather", tags=["weather"])

def enrich_current_weather(current: dict) -> dict:
    """Enrichit les données météo brutes avec les traductions et calculs de confort."""
    if not current:
        return current
        
    summary_code = current.get("summary", "")
    current["summary_translated"] = translate_condition(summary_code)
    
    wind = current.get("wind", {})
    if wind:
        wind["dir_translated"] = translate_wind_direction(wind.get("dir", ""))
        speed = wind.get("speed", 0.0)
        # S'assurer que la vitesse est en km/h pour Beaufort (Meteosource peut renvoyer m/s ou km/h selon units.
        # Si units est metric, la vitesse est en m/s par défaut sur Meteosource ?
        # ATTENTION : En metric, meteosource.com v1 renvoie la vitesse du vent en m/s.
        # Nous devons la convertir en km/h pour l'échelle de Beaufort ! (1 m/s = 3.6 km/h)
        # Validons : si units est metric, la vitesse est en m/s, donc speed * 3.6.
        # Si units est imperial, la vitesse est en mph.
        speed_kmh = speed * 3.6 # conversion m/s -> km/h
        wind["speed_kmh"] = round(speed_kmh, 1)
        wind["beaufort"] = get_wind_class(speed_kmh)
        
    temp = current.get("temperature", 0.0)
    humidity = float(current.get("humidity", 0.0))
    current["comfort"] = get_comfort_level(temp, humidity)
    
    return current

def enrich_hourly_forecast(hourly_list: list) -> list:
    """Enrichit la liste des prévisions horaires."""
    if not isinstance(hourly_list, list):
        return []
    for h in hourly_list:
        # Utiliser le code de condition 'weather' s'il est présent, sinon fallback sur 'summary'
        condition_code = h.get("weather") or h.get("summary", "")
        h["summary_translated"] = translate_condition(condition_code)
        h["time_formatted"] = format_time_fr(h.get("date", ""))
        # Conversion du vent de m/s vers km/h
        wind = h.get("wind", {})
        if wind:
            wind["speed_kmh"] = round(wind.get("speed", 0.0) * 3.6, 1)
    return hourly_list

def enrich_daily_forecast(daily_list: list) -> list:
    """Enrichit la liste des prévisions journalières."""
    if not isinstance(daily_list, list):
        return []
    for d in daily_list:
        # Utiliser le code de condition 'weather' s'il est présent, sinon fallback sur 'summary'
        condition_code = d.get("weather") or d.get("summary", "")
        d["summary_translated"] = translate_condition(condition_code)
        d["day_formatted"] = format_date_fr(d.get("day", ""))
        # Format court du jour pour le widget (ex: "Sam. 13")
        try:
            dt = datetime.strptime(d.get("day", ""), "%Y-%m-%d")
            jours_courts = ["LUN", "MAR", "MER", "JEU", "VEN", "SAM", "DIM"]
            d["day_short"] = f"{jours_courts[dt.weekday()]} {dt.day:02d}/{dt.month:02d}"
        except Exception:
            d["day_short"] = d.get("day", "")
            
        # Lever / Coucher du soleil
        astro = d.get("astro", {})
        if astro:
            astro["sunrise_formatted"] = format_time_fr(astro.get("sunrise", ""))
            astro["sunset_formatted"] = format_time_fr(astro.get("sunset", ""))
    return daily_list

@router.get("/current")
async def get_current(request: Request, db: Session = Depends(get_db)):
    """Obtient les données météo actuelles de l'utilisateur."""
    user = await get_current_user(request, db)
    update_active_user(user.id) # Marquer l'utilisateur comme actif
    
    if not user.api_key or (user.latitude is None and user.place_id is None):
         return {"error": "api_key_or_location_missing", "message": "Clé API ou localisation non configurée."}
         
    try:
        data = await MeteosourceService.get_current_weather(user, db)
        enriched_data = enrich_current_weather(data)
        
        # Obtenir l'heure de la dernière mise à jour depuis le cache
        cache_info = db.query(WeatherCache).filter(
            WeatherCache.user_id == user.id,
            WeatherCache.section == "current"
        ).first()
        
        fetched_at_str = cache_info.fetched_at.strftime("%H:%M") if cache_info else datetime.now().strftime("%H:%M")
        fetched_at_formatted = cache_info.fetched_at.strftime("%d/%m/%Y %Hh%M") if cache_info else datetime.now().strftime("%d/%m/%Y %Hh%M")
        expires_at_timestamp = cache_info.expires_at.timestamp() if cache_info else (datetime.now() + timedelta(minutes=10)).timestamp()
        is_cached = cache_info.expires_at > datetime.now() if cache_info else False
        
        return {
            "current": enriched_data,
            "fetched_at": fetched_at_str,
            "fetched_at_formatted": fetched_at_formatted,
            "expires_at_timestamp": expires_at_timestamp,
            "is_cached": is_cached,
            "quota": MeteosourceService.get_api_quota(user.id, db)
        }
    except Exception as e:
        logger.error(f"Erreur lors de la récupération météo actuelle: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast/hourly")
async def get_hourly(request: Request, db: Session = Depends(get_db)):
    """Obtient les prévisions horaires pour l'utilisateur."""
    user = await get_current_user(request, db)
    update_active_user(user.id)
    
    if not user.api_key or (user.latitude is None and user.place_id is None):
         return []
         
    try:
        data = await MeteosourceService.get_forecast_hourly(user, db)
        return enrich_hourly_forecast(data)
    except Exception as e:
        logger.error(f"Erreur lors des prévisions horaires: {e}")
        return []

@router.get("/forecast/daily")
async def get_daily(request: Request, db: Session = Depends(get_db)):
    """Obtient les prévisions journalières pour l'utilisateur."""
    user = await get_current_user(request, db)
    update_active_user(user.id)
    
    if not user.api_key or (user.latitude is None and user.place_id is None):
         return []
         
    try:
        data = await MeteosourceService.get_forecast_daily(user, db)
        return enrich_daily_forecast(data)
    except Exception as e:
        logger.error(f"Erreur lors des prévisions journalières: {e}")
        return []

# Liste de villes françaises majeures pour servir de secours en cas d'absence de connexion internet (DNS injoignable)
OFFLINE_CITIES = [
    {"name": "Paris", "country": "France", "lat": "48.8566", "lon": "2.3522", "timezone": "Europe/Paris", "place_id": "paris"},
    {"name": "Marseille", "country": "France", "lat": "43.2965", "lon": "5.3698", "timezone": "Europe/Paris", "place_id": "marseille"},
    {"name": "Lyon", "country": "France", "lat": "45.7640", "lon": "4.8357", "timezone": "Europe/Paris", "place_id": "lyon"},
    {"name": "Toulouse", "country": "France", "lat": "43.6047", "lon": "1.4442", "timezone": "Europe/Paris", "place_id": "toulouse"},
    {"name": "Nice", "country": "France", "lat": "43.7102", "lon": "7.2620", "timezone": "Europe/Paris", "place_id": "nice"},
    {"name": "Nantes", "country": "France", "lat": "47.2184", "lon": "-1.5536", "timezone": "Europe/Paris", "place_id": "nantes"},
    {"name": "Strasbourg", "country": "France", "lat": "48.5734", "lon": "7.7521", "timezone": "Europe/Paris", "place_id": "strasbourg"},
    {"name": "Bordeaux", "country": "France", "lat": "44.8378", "lon": "-0.5792", "timezone": "Europe/Paris", "place_id": "bordeaux"},
    {"name": "Lille", "country": "France", "lat": "50.6292", "lon": "3.0573", "timezone": "Europe/Paris", "place_id": "lille"},
    {"name": "Rennes", "country": "France", "lat": "48.1173", "lon": "-1.6778", "timezone": "Europe/Paris", "place_id": "rennes"},
    {"name": "Reims", "country": "France", "lat": "49.2583", "lon": "4.0317", "timezone": "Europe/Paris", "place_id": "reims"},
    {"name": "Toulon", "country": "France", "lat": "43.1242", "lon": "5.9280", "timezone": "Europe/Paris", "place_id": "toulon"},
    {"name": "Saint-Étienne", "country": "France", "lat": "45.4397", "lon": "4.3871", "timezone": "Europe/Paris", "place_id": "saint-etienne"},
    {"name": "Le Havre", "country": "France", "lat": "49.4938", "lon": "0.1077", "timezone": "Europe/Paris", "place_id": "le-havre"},
    {"name": "Grenoble", "country": "France", "lat": "45.1885", "lon": "5.7245", "timezone": "Europe/Paris", "place_id": "grenoble"},
    {"name": "Dijon", "country": "France", "lat": "47.3220", "lon": "5.0415", "timezone": "Europe/Paris", "place_id": "dijon"},
    {"name": "Angers", "country": "France", "lat": "47.4784", "lon": "-0.5632", "timezone": "Europe/Paris", "place_id": "angers"},
    {"name": "Villeurbanne", "country": "France", "lat": "45.7667", "lon": "4.8800", "timezone": "Europe/Paris", "place_id": "villeurbanne"},
    {"name": "Saint-Denis", "country": "France", "lat": "48.9362", "lon": "2.3574", "timezone": "Europe/Paris", "place_id": "saint-denis-idf"},
    {"name": "Nîmes", "country": "France", "lat": "43.8367", "lon": "4.3601", "timezone": "Europe/Paris", "place_id": "nimes"},
    {"name": "Clermont-Ferrand", "country": "France", "lat": "45.7772", "lon": "3.0870", "timezone": "Europe/Paris", "place_id": "clermont-ferrand"},
    {"name": "Aix-en-Provence", "country": "France", "lat": "43.5297", "lon": "5.4474", "timezone": "Europe/Paris", "place_id": "aix-en-provence"},
    {"name": "Le Mans", "country": "France", "lat": "48.0061", "lon": "0.1996", "timezone": "Europe/Paris", "place_id": "le-mans"},
    {"name": "Brest", "country": "France", "lat": "48.3903", "lon": "-4.4861", "timezone": "Europe/Paris", "place_id": "brest"},
    {"name": "Tours", "country": "France", "lat": "47.3941", "lon": "0.6848", "timezone": "Europe/Paris", "place_id": "tours"},
    {"name": "Amiens", "country": "France", "lat": "49.8942", "lon": "2.2957", "timezone": "Europe/Paris", "place_id": "amiens"},
    {"name": "Limoges", "country": "France", "lat": "45.8353", "lon": "1.2625", "timezone": "Europe/Paris", "place_id": "limoges"},
    {"name": "Annecy", "country": "France", "lat": "45.8992", "lon": "6.1290", "timezone": "Europe/Paris", "place_id": "annecy"},
    {"name": "Boulogne-Billancourt", "country": "France", "lat": "48.8333", "lon": "2.2500", "timezone": "Europe/Paris", "place_id": "boulogne-billancourt"},
    {"name": "Perpignan", "country": "France", "lat": "42.6976", "lon": "2.8954", "timezone": "Europe/Paris", "place_id": "perpignan"},
    {"name": "Metz", "country": "France", "lat": "49.1191", "lon": "6.1727", "timezone": "Europe/Paris", "place_id": "metz"},
    {"name": "Besançon", "country": "France", "lat": "47.2378", "lon": "6.0244", "timezone": "Europe/Paris", "place_id": "besancon"},
    {"name": "Orléans", "country": "France", "lat": "47.9030", "lon": "1.9090", "timezone": "Europe/Paris", "place_id": "orleans"},
    {"name": "Rouen", "country": "France", "lat": "49.4431", "lon": "1.0993", "timezone": "Europe/Paris", "place_id": "rouen"},
    {"name": "Mulhouse", "country": "France", "lat": "47.7483", "lon": "7.3356", "timezone": "Europe/Paris", "place_id": "mulhouse"},
    {"name": "Caen", "country": "France", "lat": "49.1829", "lon": "-0.3708", "timezone": "Europe/Paris", "place_id": "caen"},
    {"name": "Nancy", "country": "France", "lat": "48.6921", "lon": "6.1844", "timezone": "Europe/Paris", "place_id": "nancy"},
    {"name": "Tourcoing", "country": "France", "lat": "50.7239", "lon": "3.1612", "timezone": "Europe/Paris", "place_id": "tourcoing"},
    {"name": "Roubaix", "country": "France", "lat": "50.6927", "lon": "3.1778", "timezone": "Europe/Paris", "place_id": "roubaix"},
    {"name": "La Rochelle", "country": "France", "lat": "46.1601", "lon": "-1.1511", "timezone": "Europe/Paris", "place_id": "la-rochelle"}
]

@router.get("/search")
async def search_location(q: str, request: Request, db: Session = Depends(get_db)):
    """Recherche des villes via l'API Meteosource."""
    user = await get_current_user(request, db)
    api_key = decrypt_api_key(user.api_key)
    if not api_key:
        raise HTTPException(status_code=400, detail="Votre clé API n'est pas configurée dans les paramètres.")
        
    try:
        results = await MeteosourceService.search_places(q, api_key, user_id=user.id, db=db)
        return results
    except Exception as e:
        logger.warning(f"Recherche via Meteosource indisponible, tentative de repli: {e}")
        
        # En cas d'erreur de réseau/DNS avec Meteosource, on interroge l'API géographique gouvernementale (geo.api.gouv.fr)
        # qui est ouverte, gratuite, sans clé d'API et couvre les 35 000 communes de France.
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(
                    "https://geo.api.gouv.fr/communes",
                    params={
                        "nom": q,
                        "limit": 15,
                        "fields": "nom,code,centre,departement"
                    }
                )
                if response.status_code == 200:
                    communes = response.json()
                    if communes:
                        gouv_results = []
                        for c in communes:
                            if "centre" in c and "coordinates" in c["centre"]:
                                # GeoJSON: [longitude, latitude]
                                lon, lat = c["centre"]["coordinates"]
                                dept_name = c.get("departement", {}).get("nom", "")
                                dept_code = c.get("departement", {}).get("code", "")
                                suffix = f" ({dept_code} - {dept_name})" if dept_code else ""
                                gouv_results.append({
                                    "name": f"{c['nom']}{suffix}",
                                    "country": "France",
                                    "lat": str(lat),
                                    "lon": str(lon),
                                    "timezone": "Europe/Paris",
                                    "place_id": f"gouv-{c['code']}"
                                })
                        if gouv_results:
                            logger.info(f"Retour de {len(gouv_results)} communes depuis geo.api.gouv.fr pour '{q}'")
                            return gouv_results
        except Exception as gouv_err:
            logger.warning(f"Recherche via geo.api.gouv.fr indisponible, tentative de repli local: {gouv_err}")
        
        # En cas de coupure réseau complète (les deux API sont inaccessibles), on fournit un fallback local restreint
        q_lower = q.lower()
        fallback_results = [
            city for city in OFFLINE_CITIES 
            if q_lower in city["name"].lower()
        ]
        if fallback_results:
            logger.info(f"Retour de {len(fallback_results)} résultats de fallback local pour '{q}'")
            return fallback_results
            
        raise HTTPException(
            status_code=503, 
            detail="Le service de recherche de météo est actuellement injoignable (problème de connexion réseau ou DNS)."
        )

@router.post("/refresh")
async def force_refresh(request: Request, db: Session = Depends(get_db)):
    """Force le rafraîchissement des données météo en contournant le cache temporairement."""
    user = await get_current_user(request, db)
    update_active_user(user.id)
    
    if not user.api_key:
        raise HTTPException(status_code=400, detail="Clé API non configurée.")
        
    try:
        # On supprime le cache existant pour forcer l'appel API direct
        db.query(WeatherCache).filter(WeatherCache.user_id == user.id).delete()
        db.commit()
        
        # Appel API direct
        await MeteosourceService.get_current_weather(user, db)
        return {"message": "Données météo rafraîchies avec succès."}
    except Exception as e:
        logger.error(f"Erreur lors du refresh forcé: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def _get_user_for_sse(request: Request, db: Session):
    """Authentification SSE : le header Authorization n'est pas supporté par EventSource,
    on accepte donc un token d'accès passé en paramètre d'URL ?token=... ou via cookie legacy.
    """
    from routers.auth import get_access_token_from_request
    access_token = get_access_token_from_request(request)
    if not access_token:
        access_token = request.query_params.get("token")
    
    if access_token:
        from jose import jwt as jose_jwt
        try:
            from config import settings
            payload = jose_jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"])
            username = payload.get("sub")
            if username and payload.get("type") == "access":
                user = db.query(User).filter(User.username == username, User.is_active == True).first()
                if user:
                    return user
        except Exception:
            pass
    
    # Fallback sur la session/cookie legacy
    try:
        return await get_current_user(request, db)
    except Exception:
        raise HTTPException(status_code=401, detail="Non authentifié")


@router.get("/stream")
async def weather_stream(request: Request, db: Session = Depends(get_db)):
    """
    Server-Sent Events (SSE) pour notifier le frontend en temps réel des rafraîchissements météo.
    """
    try:
        user = await _get_user_for_sse(request, db)
    except Exception:
        raise HTTPException(status_code=401, detail="Non authentifié")
        
    update_active_user(user.id)
    
    async def event_generator():
        last_fetched_at = None
        
        while True:
            # Vérifier si le client s'est déconnecté
            if await request.is_disconnected():
                logger.info(f"Client SSE déconnecté pour l'utilisateur {user.username}")
                break
                
            # Vérifier l'état du cache de l'utilisateur en base de données
            # On recrée une session locale à chaque itération car le générateur s'exécute sur le long cours
            # et le session injecté par FastAPI au départ pourrait expirer ou être fermé.
            from database.database import SessionLocal
            check_db = SessionLocal()
            try:
                # S'assurer de recharger le profil utilisateur actualisé
                current_user = check_db.query(User).filter(User.id == user.id).first()
                if not current_user:
                    break
                    
                cache_entry = check_db.query(WeatherCache).filter(
                    WeatherCache.user_id == current_user.id,
                    WeatherCache.section == "current"
                ).first()
                
                if not cache_entry:
                    # Si aucun cache n'existe (nouvel utilisateur ou reset de base), on force une première récupération
                    logger.info(f"Premier chargement météo initial pour {current_user.username} via le flux SSE...")
                    try:
                        await MeteosourceService.get_current_weather(current_user, check_db)
                        # Recharger l'entrée cache après récupération
                        cache_entry = check_db.query(WeatherCache).filter(
                            WeatherCache.user_id == current_user.id,
                            WeatherCache.section == "current"
                        ).first()
                    except Exception as ex:
                        logger.error(f"Erreur d'initialisation du cache météo pour {current_user.username} dans le flux SSE: {ex}")
                
                if cache_entry:
                    current_fetched_at = cache_entry.fetched_at
                    
                    # Si c'est la première exécution ou si les données ont été mises à jour
                    if last_fetched_at is None or current_fetched_at > last_fetched_at:
                        last_fetched_at = current_fetched_at
                        
                        # Récupérer toutes les données enrichies
                        current_data = enrich_current_weather(json.loads(cache_entry.data))
                        
                        hourly_entry = check_db.query(WeatherCache).filter(
                            WeatherCache.user_id == current_user.id,
                            WeatherCache.section == "hourly"
                        ).first()
                        hourly_data = enrich_hourly_forecast(json.loads(hourly_entry.data)) if hourly_entry else []
                        
                        daily_entry = check_db.query(WeatherCache).filter(
                            WeatherCache.user_id == current_user.id,
                            WeatherCache.section == "daily"
                        ).first()
                        daily_data = enrich_daily_forecast(json.loads(daily_entry.data)) if daily_entry else []
                        
                        payload = {
                            "current": current_data,
                            "hourly": hourly_data[:24],
                            "daily": daily_data,
                            "fetched_at": current_fetched_at.strftime("%H:%M"),
                            "fetched_at_formatted": current_fetched_at.strftime("%d/%m/%Y %Hh%M"),
                            "expires_at_timestamp": cache_entry.expires_at.timestamp() if cache_entry else (datetime.now() + timedelta(minutes=10)).timestamp(),
                            "is_cached": cache_entry.expires_at > datetime.now()
                        }
                        
                        yield f"event: weather_update\ndata: {json.dumps(payload)}\n\n"
            except Exception as e:
                logger.error(f"Erreur dans le flux SSE pour {user.username} : {e}")
            finally:
                check_db.close()
                
            # Attendre 15 secondes avant de revérifier s'il y a du nouveau contenu
            await asyncio.sleep(15)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no" # Indispensable pour Nginx pour éviter la mise en cache du flux
        }
    )
