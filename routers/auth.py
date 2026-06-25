# /home/romain/Python/StationMeteo/routers/auth.py
import logging
from datetime import datetime, timedelta
import uuid
from typing import Optional
import bcrypt

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from config import settings
from database.database import get_db
from database.models import User, UserSession
from schemas.user import UserCreate, UserLogin, UserResponse
from services.scheduler_service import update_active_user

logger = logging.getLogger("weather_station")

router = APIRouter(prefix="/auth", tags=["auth"])

# Gestionnaire simple de Rate Limiting pour le login en mémoire
# Clé : IP, Valeur : Liste des datetimes des tentatives
LOGIN_ATTEMPTS = {}

def check_login_rate_limit(ip: str):
    """Vérifie si l'IP a dépassé 5 tentatives en 15 minutes."""
    now = datetime.now()
    cutoff = now - timedelta(minutes=15)
    
    # Récupérer et nettoyer les anciennes tentatives
    attempts = LOGIN_ATTEMPTS.get(ip, [])
    attempts = [t for t in attempts if t > cutoff]
    LOGIN_ATTEMPTS[ip] = attempts
    
    if len(attempts) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de tentatives de connexion. Réessayez dans 15 minutes."
        )

def record_login_attempt(ip: str):
    """Enregistre une tentative de connexion pour l'IP donnée."""
    if ip not in LOGIN_ATTEMPTS:
        LOGIN_ATTEMPTS[ip] = []
    LOGIN_ATTEMPTS[ip].append(datetime.now())


# Fonctions d'authentification utilitaires
def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    # bcrypt.hashpw s'attend à recevoir des octets (bytes)
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")

def create_refresh_token(data: dict, jti: str, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "jti": jti, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")


def get_token_from_header(request: Request, token_type: str = "access") -> Optional[str]:
    """Extrait un token Bearer depuis le header Authorization.
    Certains hébergeurs (O2switch/Passenger) suppriment ou renomment le header Authorization
    (par exemple en HTTP_AUTHORIZATION ou http_authorization). On accepte donc plusieurs
    variantes du header, ainsi que les headers alternatifs X-Authorization et X-Access-Token.
    """
    # Liste des noms possibles pour le header, avec le format attendu :
    # - Bearer token pour Authorization, X-Authorization et leurs variantes WSGI
    # - Valeur brute pour X-Access-Token et ses variantes
    bearer_headers = (
        "Authorization", "authorization",
        "HTTP_AUTHORIZATION", "http_authorization",
        "X-Authorization", "x-authorization",
        "HTTP_X_AUTHORIZATION", "http_x_authorization",
    )
    raw_token_headers = (
        "X-Access-Token", "x-access-token",
        "HTTP_X_ACCESS_TOKEN", "http_x_access_token",
    )
    
    for header_name in bearer_headers:
        auth_header = request.headers.get(header_name)
        if not auth_header or not auth_header.startswith("Bearer "):
            continue
        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"], options={"verify_exp": False})
            if payload.get("type") == token_type:
                return token
        except JWTError:
            pass
    
    for header_name in raw_token_headers:
        token = request.headers.get(header_name)
        if not token:
            continue
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"], options={"verify_exp": False})
            if payload.get("type") == token_type:
                return token
        except JWTError:
            pass
    
    return None


def _get_passenger_cookies(request: Request) -> dict:
    """Passenger/O2switch renomme parfois le header Cookie en http_cookie/HTTP_COOKIE.
    Cette fonction parse manuellement ce header si request.cookies est vide.
    """
    if request.cookies:
        return dict(request.cookies)
    
    cookie_header = request.headers.get("Cookie") or request.headers.get("cookie") or request.headers.get("HTTP_COOKIE") or request.headers.get("http_cookie")
    if not cookie_header:
        return {}
    
    cookies = {}
    for part in cookie_header.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            key, value = part.split("=", 1)
            cookies[key.strip()] = value.strip()
    return cookies


def get_access_token_from_request(request: Request) -> Optional[str]:
    """Extrait le token d'accès depuis header, puis cookie legacy."""
    token = get_token_from_header(request, "access")
    if token:
        return token
    cookies = _get_passenger_cookies(request)
    return cookies.get("access_token")


def get_refresh_token_from_request(request: Request) -> Optional[str]:
    """Extrait le refresh token depuis header, puis cookie legacy."""
    token = get_token_from_header(request, "refresh")
    if token:
        return token
    cookies = _get_passenger_cookies(request)
    return cookies.get("refresh_token")


# Dépendance pour obtenir l'utilisateur actuel
async def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    # 1. Méthode principale : header Authorization (Bearer token)
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            username = payload.get("sub")
            if username and payload.get("type") == "access":
                user = db.query(User).filter(User.username == username, User.is_active == True).first()
                if user:
                    logger.debug(f"get_current_user - utilisateur trouvé via Authorization: {user.username}")
                    update_active_user(user.id)
                    return user
        except JWTError:
            pass
    
    # 2. Méthode secondaire : session signée Starlette
    user_id = request.session.get("user_id")
    if user_id:
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if user:
            logger.debug(f"get_current_user - utilisateur trouvé via session: {user.username}")
            update_active_user(user.id)
            return user
    
    # 3. Fallback sur les cookies JWT legacy
    access_token = get_access_token_from_request(request)
    refresh_token = get_refresh_token_from_request(request)
    logger.debug(f"get_current_user - access_token présent: {bool(access_token)}, refresh_token présent: {bool(refresh_token)}")
    
    if not access_token:
        if refresh_token:
            try:
                payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
                if payload.get("type") != "refresh":
                    raise JWTError()
                
                jti = payload.get("jti")
                username = payload.get("sub")
                
                session_db = db.query(UserSession).filter(UserSession.id == jti, UserSession.is_active == True).first()
                if not session_db or session_db.expires_at < datetime.utcnow():
                    raise JWTError()
                
                user = db.query(User).filter(User.username == username, User.is_active == True).first()
                if user:
                    return user
            except JWTError as e:
                logger.warning(f"get_current_user - refresh token invalide/expiré: {e}")
                pass
        
        logger.warning(
            "get_current_user - aucun token d'accès valide reçu. "
            f"Authorization={bool(request.headers.get('Authorization'))}, "
            f"X-Authorization={bool(request.headers.get('X-Authorization'))}, "
            f"X-Access-Token={bool(request.headers.get('X-Access-Token'))}, "
            f"cookies={list(request.cookies.keys())}, session_user_id={request.session.get('user_id')}"
        )
        raise HTTPException(
            status_code=status.HTTP_418_IM_A_TEAPOT,
            detail="Non authentifié"
        )

    try:
        payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Token d'accès invalide")
        
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token d'accès invalide")
    except JWTError:
        if refresh_token:
            try:
                payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
                jti = payload.get("jti")
                username = payload.get("sub")
                
                session_db = db.query(UserSession).filter(UserSession.id == jti, UserSession.is_active == True).first()
                if session_db and session_db.expires_at > datetime.utcnow():
                    user = db.query(User).filter(User.username == username, User.is_active == True).first()
                    if user:
                        return user
            except JWTError:
                pass
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expirée ou invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.username == username, User.is_active == True).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable ou inactif")
    return user


# Routes d'authentification
@router.post("/register", response_model=UserResponse)
async def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Crée un nouveau compte utilisateur."""
    # Vérifier l'unicité
    db_user_username = db.query(User).filter(User.username == user_in.username).first()
    if db_user_username:
        raise HTTPException(status_code=400, detail="Ce nom d'utilisateur est déjà pris.")
    
    db_user_email = db.query(User).filter(User.email == user_in.email).first()
    if db_user_email:
        raise HTTPException(status_code=400, detail="Cette adresse email est déjà enregistrée.")
    
    # Hachage du mot de passe
    hashed_password = get_password_hash(user_in.password)
    
    db_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_password,
        timezone="Europe/Paris",
        units="metric"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@router.post("/login")
async def login(request: Request, response: Response, user_in: UserLogin, db: Session = Depends(get_db)):
    """Authentifie l'utilisateur et génère les cookies JWT."""
    client_ip = request.client.host if request.client else "unknown"
    check_login_rate_limit(client_ip)
    
    user = db.query(User).filter(User.username == user_in.username, User.is_active == True).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        record_login_attempt(client_ip)
        raise HTTPException(status_code=400, detail="Nom d'utilisateur ou mot de passe incorrect.")
    
    # Génération d'un ID unique de session (JTI)
    jti = str(uuid.uuid4())
    
    # Création des jetons
    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_refresh_token(data={"sub": user.username}, jti=jti)
    
    # Enregistrement de la session en DB
    session_expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db_session = UserSession(
        id=jti,
        user_id=user.id,
        refresh_token=refresh_token,
        expires_at=session_expire
    )
    db.add(db_session)
    db.commit()
    
    # Définition des cookies legacy (en plus de la session signée)
    # Secure=True car l'application est en production sur HTTPS.
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=True
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
        expires=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
        samesite="lax",
        secure=True
    )
    
    # Stocker l'identifiant utilisateur dans la session signée (Starlette SessionMiddleware)
    request.session["user_id"] = user.id
    
    logger.info(f"Connexion réussie pour {user.username} - session créée avec user_id={user.id}")
    return {
        "message": "Connexion réussie",
        "user": {"username": user.username, "email": user.email},
        "access_token": access_token,
        "refresh_token": refresh_token
    }

@router.post("/logout")
async def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    """Déconnecte l'utilisateur en invalidant la session DB et en supprimant les cookies."""
    refresh_token = get_refresh_token_from_request(request)
    
    # Si le token n'est pas dans le header ni dans le cookie, tenter de le lire dans le corps JSON
    if not refresh_token:
        try:
            body = await request.json()
            refresh_token = body.get("refresh_token")
        except Exception:
            pass
    
    if refresh_token:
        try:
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
            jti = payload.get("jti")
            # Invalidation de la session en DB
            session_db = db.query(UserSession).filter(UserSession.id == jti).first()
            if session_db:
                db.delete(session_db)
                db.commit()
        except JWTError:
            pass
            
    # Suppression de la session signée
    request.session.clear()
    
    # Suppression des cookies legacy
    response.delete_cookie("access_token", path="/", samesite="lax", secure=True)
    response.delete_cookie("refresh_token", path="/", samesite="lax", secure=True)
    
    return {"message": "Déconnexion réussie"}

@router.post("/refresh")
async def refresh(request: Request, response: Response, db: Session = Depends(get_db)):
    """Renouvelle le token d'accès grâce au token de rafraîchissement."""
    refresh_token = get_refresh_token_from_request(request)
    
    if not refresh_token:
        try:
            body = await request.json()
            refresh_token = body.get("refresh_token")
        except Exception:
            pass
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Session expirée, veuillez vous reconnecter.")
        
    try:
        payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "refresh":
            raise JWTError()
        jti = payload.get("jti")
        username = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Session invalide, veuillez vous reconnecter.")
        
    # Vérification de la session en base de données
    session_db = db.query(UserSession).filter(UserSession.id == jti, UserSession.is_active == True).first()
    if not session_db or session_db.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Session expirée ou révoquée.")
        
    user = db.query(User).filter(User.username == username, User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable ou inactif.")
        
    # Génération du nouvel access token
    access_token = create_access_token(data={"sub": user.username})
    
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=True
    )
    
    return {"message": "Token rafraîchi"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Retourne l'utilisateur actuellement connecté."""
    return current_user

@router.get("/debug")
async def auth_debug(request: Request):
    """Route temporaire de debug pour vérifier les cookies, la session et les headers reçus par le serveur."""
    import hashlib
    secret_hash = hashlib.sha256(settings.SECRET_KEY.encode()).hexdigest()[:16]
    
    # Indiquer si le serveur voit un token via l'une des méthodes supportées
    access_token = get_access_token_from_request(request)
    refresh_token = get_refresh_token_from_request(request)
    passenger_cookies = _get_passenger_cookies(request)
    
    return {
        "cookies_parsed_by_starlette": list(request.cookies.keys()),
        "passenger_cookies_parsed": list(passenger_cookies.keys()),
        "has_access_token": "access_token" in passenger_cookies,
        "has_refresh_token": "refresh_token" in passenger_cookies,
        "session_content": dict(request.session),
        "session_user_id": request.session.get("user_id"),
        "server_secret_key_hash": secret_hash,
        "authorization_header_present": bool(request.headers.get("Authorization")),
        "x_authorization_header_present": bool(request.headers.get("X-Authorization")),
        "x_access_token_header_present": bool(request.headers.get("X-Access-Token")),
        "access_token_recognized": bool(access_token),
        "refresh_token_recognized": bool(refresh_token),
        "headers": {k: v for k, v in request.headers.items() if k.lower() in ("host", "referer", "x-forwarded-proto", "x-forwarded-host", "authorization", "x-authorization", "x-access-token", "cookie", "http_cookie")}
    }


@router.get("/db-check")
async def auth_db_check(request: Request, db: Session = Depends(get_db)):
    """Route de diagnostic : affiche l'état de l'utilisateur en base (sans les secrets)."""
    try:
        user = await get_current_user(request, db)
    except HTTPException:
        return {"authenticated": False, "detail": "Non authentifié"}
    
    from services.meteosource_service import decrypt_api_key
    raw_api_key = decrypt_api_key(user.api_key) if user.api_key else ""
    
    return {
        "authenticated": True,
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "api_key_set": bool(user.api_key),
        "api_key_decryptable": bool(raw_api_key),
        "api_key_prefix": raw_api_key[:4] if raw_api_key else "",
        "latitude": user.latitude,
        "longitude": user.longitude,
        "city_name": user.city_name,
        "place_id": user.place_id,
        "timezone": user.timezone,
        "units": user.units,
    }


@router.get("/client-check")
async def auth_client_check(request: Request):
    """Route de diagnostic : retourne exactement ce que le serveur a reçu du client.
    À appeler depuis le frontend avec un token pour vérifier qu'il arrive bien.
    """
    import hashlib
    secret_hash = hashlib.sha256(settings.SECRET_KEY.encode()).hexdigest()[:16]
    access_token = get_access_token_from_request(request)
    refresh_token = get_refresh_token_from_request(request)
    
    # Tenter de décoder le token (sans vérifier l'expiration) pour confirmer la clé secrète
    token_info = {"present": bool(access_token)}
    if access_token:
        try:
            payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"], options={"verify_exp": False})
            token_info.update({
                "decodable": True,
                "username": payload.get("sub"),
                "type": payload.get("type"),
            })
        except Exception as e:
            token_info.update({"decodable": False, "error": str(e)})
    
    return {
        "server_secret_key_hash": secret_hash,
        "access_token_present": bool(access_token),
        "refresh_token_present": bool(refresh_token),
        "token_info": token_info,
        "all_headers": dict(request.headers),
        "cookies_starlette": list(request.cookies.keys()),
        "cookies_passenger": _get_passenger_cookies(request),
        "session": dict(request.session),
    }

@router.get("/verify")
async def auth_verify(request: Request, db: Session = Depends(get_db)):
    """Route temporaire de debug : tente de décoder le token et indique pourquoi il échoue."""
    import hashlib
    from jose.exceptions import JWTError as JoseJWTError
    
    access_token = get_access_token_from_request(request)
    secret_hash = hashlib.sha256(settings.SECRET_KEY.encode()).hexdigest()[:16]
    
    if not access_token:
        return {"authenticated": False, "reason": "no_access_token", "server_secret_key_hash": secret_hash}
    
    try:
        payload = jwt.decode(access_token, settings.SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        user = db.query(User).filter(User.username == username, User.is_active == True).first()
        if user:
            return {"authenticated": True, "username": username, "server_secret_key_hash": secret_hash}
        return {"authenticated": False, "reason": "user_not_found_or_inactive", "username": username, "server_secret_key_hash": secret_hash}
    except JoseJWTError as e:
        return {"authenticated": False, "reason": "jwt_error", "detail": str(e), "server_secret_key_hash": secret_hash}
    except Exception as e:
        return {"authenticated": False, "reason": "exception", "detail": str(e), "server_secret_key_hash": secret_hash}
