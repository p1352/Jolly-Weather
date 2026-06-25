# /home/romain/Python/StationMeteo/main.py
import logging
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from config import settings, BASE_DIR
from database.database import init_db, get_db
from database.models import User
from routers import auth, user, weather
from services.scheduler_service import start_scheduler, shutdown_scheduler

# Configuration du logging structuré (chemin absolu pour compatibilité O2switch)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(str(BASE_DIR / "weather_station.log"), encoding="utf-8")
    ]
)
logger = logging.getLogger("weather_station")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gère le cycle de vie de l'application (Démarrage et Arrêt)."""
    logger.info("Démarrage de l'application Station Météo...")
    # Initialisation de la base de données
    init_db()
    # Démarrage du scheduler en arrière-plan
    start_scheduler()
    yield
    # Arrêt du scheduler à la fermeture
    shutdown_scheduler()
    logger.info("Arrêt de l'application Station Météo.")

app = FastAPI(
    title="Jelly Wireless Weather Station",
    description="Application web complète de station météo dynamique",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.DEBUG,
    root_path=settings.APP_ROOT_PATH
)

# Middleware de session signée (plus robuste que les cookies JWT custom)
# https_only=True force le flag Secure, obligatoire pour que le cookie soit envoyé en HTTPS.
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="session",
    max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    same_site="lax",
    https_only=True
)

# Configuration de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware pour les en-têtes de sécurité
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    # CSP adaptée pour inclure Leaflet.js (cartes OpenStreetMap) et Google Fonts (Orbitron/DS-Digital)
    csp_directives = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://unpkg.com; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: https://*.tile.openstreetmap.org https://*.basemaps.cartocdn.com https://unpkg.com; "
        "connect-src 'self' https://unpkg.com ws: wss:; "
        "frame-ancestors 'none';"
    )
    response.headers["Content-Security-Policy"] = csp_directives
    return response

# Montage des fichiers statiques (chemin absolu pour compatibilité O2switch)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Configuration des templates Jinja2
templates = Jinja2Templates(directory="templates")

# Inclusion des routeurs API
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(weather.router)

# Gestionnaire d'erreur global pour logger les erreurs 500 non gérées
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Erreur 500 non gérée sur {request.method} {request.url}: {exc}")
    return HTMLResponse("<h1>Erreur interne du serveur</h1>", status_code=500)

# Aide pour vérifier l'état d'authentification sur les pages HTML
async def is_authenticated(request: Request, db: Session) -> bool:
    # 1. Vérifier le header Authorization (Bearer token) - méthode principale pour localStorage
    from routers.auth import get_access_token_from_request
    access_token = get_access_token_from_request(request)
    logger.debug(f"is_authenticated - access_token présent: {bool(access_token)}")
    if access_token:
        try:
            payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"])
            username = payload.get("sub")
            if username:
                user = db.query(User).filter(User.username == username, User.is_active == True).first()
                logger.debug(f"is_authenticated - utilisateur trouvé via JWT: {user is not None}")
                return user is not None
        except JWTError as e:
            logger.warning(f"is_authenticated - JWT invalide: {e}")
    
    # 2. Vérifier la session signée Starlette (fallback)
    user_id = request.session.get("user_id")
    if user_id:
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if user:
            logger.debug(f"is_authenticated - utilisateur trouvé via session: {user.username}")
            return True
    return False

# Routes des pages web HTML
@app.get("/", response_class=RedirectResponse)
async def root(request: Request, db: Session = Depends(get_db)):
    """Redirige la racine vers la station ou la connexion selon l'auth."""
    if await is_authenticated(request, db):
        return RedirectResponse(url="/station", status_code=status.HTTP_303_SEE_OTHER)
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, db: Session = Depends(get_db)):
    """Page de connexion."""
    if await is_authenticated(request, db):
        return RedirectResponse(url="/station", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, db: Session = Depends(get_db)):
    """Page d'inscription."""
    if await is_authenticated(request, db):
        return RedirectResponse(url="/station", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="register.html")

@app.get("/station", response_class=HTMLResponse)
async def station_page(request: Request, db: Session = Depends(get_db)):
    """Page principale de la station météo plein écran (connexion requise)."""
    from routers.auth import get_access_token_from_request, get_refresh_token_from_request
    user = None
    
    # 1. Méthode principale : token d'accès dans le header (localStorage)
    access_token = get_access_token_from_request(request)
    if access_token:
        try:
            payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"])
            username = payload.get("sub")
            if username:
                user = db.query(User).filter(User.username == username, User.is_active == True).first()
        except JWTError:
            pass
    
    # 2. Fallback sur la session signée Starlette
    if not user:
        user_id = request.session.get("user_id")
        if user_id:
            user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    
    # 3. Fallback sur les cookies JWT legacy
    if not user:
        refresh_token = get_refresh_token_from_request(request)
        if refresh_token:
            try:
                payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
                jti = payload.get("jti")
                username = payload.get("sub")
                from database.models import UserSession
                session_db = db.query(UserSession).filter(UserSession.id == jti, UserSession.is_active == True).first()
                if session_db and session_db.expires_at > datetime.utcnow():
                    user = db.query(User).filter(User.username == username, User.is_active == True).first()
            except Exception:
                pass

    # spa_auth = True indique au frontend de vérifier localStorage au lieu de se fier aux cookies.
    # On l'active seulement si l'utilisateur n'est pas authentifié côté serveur.
    spa_auth = user is None

    if not user:
        # Mode SPA-like : on rend la page et le JS redirigera si pas de token localStorage.
        # Cela contourne les problèmes de cookies sur O2switch.
        logger.info("station_page - utilisateur non authentifié via serveur, rendu SPA")
        return templates.TemplateResponse(
            request=request,
            name="station.html",
            context={
                "user": None,
                "has_api_key": False,
                "has_location": False,
                "spa_auth": spa_auth
            }
        )

    # Vérifier si l'utilisateur a configuré sa clé API et sa position
    has_api_key = bool(user.api_key)
    has_location = user.latitude is not None and user.longitude is not None
    
    return templates.TemplateResponse(
        request=request,
        name="station.html",
        context={
            "user": user,
            "has_api_key": has_api_key,
            "has_location": has_location,
            "spa_auth": spa_auth
        }
    )
