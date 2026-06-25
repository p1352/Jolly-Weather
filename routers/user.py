# /home/romain/Python/StationMeteo/routers/user.py
import logging
from typing import Optional
import pytz

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import User
from routers.auth import get_current_user, get_password_hash, verify_password
from schemas.user import ApiKeyUpdate, LocationUpdate, PasswordChange, PreferencesUpdate, SettingsSave, UserUpdate, UserResponse
from services.meteosource_service import encrypt_api_key, decrypt_api_key, MeteosourceService

logger = logging.getLogger("weather_station")

router = APIRouter(prefix="/user", tags=["user"])

# Configuration des templates Jinja2
templates = Jinja2Templates(directory="templates")

@router.get("/settings", response_class=HTMLResponse)
async def get_settings_page(request: Request, db: Session = Depends(get_db)):
    """Affiche la page des paramètres utilisateur.
    
    En mode SPA, on ne redirige plus si l'utilisateur n'est pas authentifié côté serveur.
    Le JS vérifiera le token dans localStorage et redirigera si besoin.
    """
    try:
        user = await get_current_user(request, db)
    except HTTPException:
        user = None
    
    # Récupérer les fuseaux horaires courants
    timezones = pytz.common_timezones
    
    # spa_auth = True indique au frontend de vérifier localStorage au lieu de se fier aux cookies.
    # On l'active seulement si l'utilisateur n'est pas authentifié côté serveur.
    spa_auth = user is None

    if user is None:
        return templates.TemplateResponse(
            request=request,
            name="settings.html",
            context={
                "user": None,
                "timezones": timezones,
                "masked_api_key": "",
                "raw_api_key": "",
                "api_key_set": False,
                "quota": None,
                "spa_auth": spa_auth
            }
        )
    
    # Déchiffrer la clé API pour l'affichage masqué (on n'affiche que les premiers et derniers caractères)
    raw_api_key = decrypt_api_key(user.api_key) if user.api_key else ""
    masked_api_key = f"{raw_api_key[:4]}...{raw_api_key[-4:]}" if len(raw_api_key) > 8 else raw_api_key
    
    # Récupérer les informations de quota d'appel API
    quota = MeteosourceService.get_api_quota(user.id, db)

    return templates.TemplateResponse(
        request=request,
        name="settings.html",
        context={
            "user": user,
            "timezones": timezones,
            "masked_api_key": masked_api_key,
            "raw_api_key": raw_api_key,
            "api_key_set": bool(user.api_key),
            "quota": quota,
            "spa_auth": spa_auth
        }
    )

@router.post("/settings")
async def save_settings(
    request: Request,
    settings_in: SettingsSave,
    db: Session = Depends(get_db)
):
    """Enregistre les préférences de compte et d'affichage."""
    try:
        user = await get_current_user(request, db)
    except HTTPException:
        raise HTTPException(status_code=401, detail="Session expirée")

    username = settings_in.username
    email = settings_in.email
    units = settings_in.units
    timezone = settings_in.timezone
    logger.info(f"save_settings - payload reçu: username={username}, email={email}, units={units}, timezone={timezone}")

    # Vérification unicité si changé
    if username != user.username:
        exist = db.query(User).filter(User.username == username).first()
        if exist:
            raise HTTPException(status_code=400, detail="Nom d'utilisateur déjà pris.")
        user.username = username

    if email != user.email:
        exist = db.query(User).filter(User.email == email).first()
        if exist:
            raise HTTPException(status_code=400, detail="Adresse email déjà enregistrée.")
        user.email = email

    user.units = units
    user.timezone = timezone
    db.commit()

    return {"message": "Paramètres enregistrés avec succès"}

@router.put("/api-key")
async def update_api_key(request: Request, api_key_in: ApiKeyUpdate, db: Session = Depends(get_db)):
    """Met à jour et chiffre la clé API Meteosource de l'utilisateur."""
    user = await get_current_user(request, db)
    
    # Optionnel: On peut tenter de tester la clé ici avant de la sauvegarder
    api_key_valid = True
    try:
        await MeteosourceService.search_places("Paris", api_key_in.api_key, user_id=user.id, db=db)
    except Exception as e:
        logger.warning(f"La validation automatique de la clé API avec Meteosource a échoué: {e}")
        api_key_valid = False

    user.api_key = encrypt_api_key(api_key_in.api_key)
    db.commit()
    
    if not api_key_valid:
        return {
            "message": "Clé API sauvegardée de manière sécurisée (mais non vérifiée par le serveur).",
            "warning": True
        }
    
    return {"message": "Clé API mise à jour et validée avec succès."}

@router.put("/location")
async def update_location(request: Request, location_in: LocationUpdate, db: Session = Depends(get_db)):
    """Met à jour les informations de localisation géographique de l'utilisateur."""
    user = await get_current_user(request, db)
    
    user.latitude = location_in.latitude
    user.longitude = location_in.longitude
    user.city_name = location_in.city_name
    if location_in.place_id:
        user.place_id = location_in.place_id
        
    db.commit()
    return {"message": f"Localisation mise à jour : {location_in.city_name}"}

@router.put("/password")
async def change_password(request: Request, pw_in: PasswordChange, db: Session = Depends(get_db)):
    """Modifie le mot de passe de l'utilisateur."""
    user = await get_current_user(request, db)
    
    if not verify_password(pw_in.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="L'ancien mot de passe est incorrect.")
        
    user.hashed_password = get_password_hash(pw_in.new_password)
    db.commit()
    return {"message": "Mot de passe modifié avec succès."}

@router.delete("/account")
async def delete_account(request: Request, db: Session = Depends(get_db)):
    """Supprime définitivement le compte de l'utilisateur et ses données associées."""
    user = await get_current_user(request, db)
    
    db.delete(user)
    db.commit()
    
    # Effacer la session et les cookies legacy
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    request.session.clear()
    response.delete_cookie("access_token", path="/", samesite="lax", secure=True)
    response.delete_cookie("refresh_token", path="/", samesite="lax", secure=True)
    return response
