# /home/romain/Python/StationMeteo/services/translation_service.py
import datetime

WEATHER_CONDITIONS = {
    "sunny": "Ensoleillé",
    "partly_sunny": "Éclaircies",
    "clear": "Ciel dégagé",
    "mostly_clear": "Principalement dégagé",
    "partly_cloudy": "Partiellement nuageux",
    "mostly_cloudy": "Principalement nuageux",
    "overcast": "Couvert",
    "fog": "Brouillard",
    "light_fog": "Brouillard léger",
    "drizzle": "Bruine",
    "rain": "Pluie",
    "light_rain": "Pluie légère",
    "moderate_rain": "Pluie modérée",
    "heavy_rain": "Pluie forte",
    "freezing_rain": "Pluie verglaçante",
    "light_snow": "Neige légère",
    "snow": "Neige",
    "heavy_snow": "Neige abondante",
    "snow_showers_slight": "Averses de neige légères",
    "snow_showers_heavy": "Averses de neige intenses",
    "sleet": "Grésil",
    "thunderstorm": "Orage",
    "thunderstorm_with_hail": "Orage avec grêle",
    "tornado": "Tornade",
    "rain_shower": "Averses de pluie",
    "snow_shower": "Averses de neige",
    "thunderstorm_shower": "Averses orageuses",
    "hail_shower": "Averses de grêle",
    "heavy_rain_shower": "Fortes averses",
    "light_rain_shower": "Faibles averses",
    "heavy_snow_shower": "Fortes averses de neige",
    "light_snow_shower": "Faibles averses de neige",
}

WIND_DIRECTIONS = {
    "N": "Nord", "NNE": "Nord-Nord-Est", "NE": "Nord-Est",
    "ENE": "Est-Nord-Est", "E": "Est", "ESE": "Est-Sud-Est",
    "SE": "Sud-Est", "SSE": "Sud-Sud-Est", "S": "Sud",
    "SSW": "Sud-Sud-Ouest", "SW": "Sud-Ouest",
    "WSW": "Ouest-Sud-Ouest", "W": "Ouest",
    "WNW": "Ouest-Nord-Ouest", "NW": "Nord-Ouest",
    "NNW": "Nord-Nord-Ouest"
}

WIND_SPEED_CLASS = {
    # Échelle de Beaufort traduite (vitesse en km/h)
    (0.0, 1.0): {"label": "Calme", "class": 0},
    (1.0, 6.0): {"label": "Très légère brise", "class": 1},
    (6.0, 12.0): {"label": "Légère brise", "class": 2},
    (12.0, 20.0): {"label": "Petite brise", "class": 3},
    (20.0, 29.0): {"label": "Jolie brise", "class": 4},
    (29.0, 39.0): {"label": "Bonne brise", "class": 5},
    (39.0, 50.0): {"label": "Vent frais", "class": 6},
    (50.0, 62.0): {"label": "Grand frais", "class": 7},
    (62.0, 75.0): {"label": "Coup de vent", "class": 8},
    (75.0, 89.0): {"label": "Fort coup de vent", "class": 9},
    (89.0, 103.0): {"label": "Tempête", "class": 10},
    (103.0, 118.0): {"label": "Violente tempête", "class": 11},
    (118.0, 999.0): {"label": "Ouragan", "class": 12},
}

DAYS_FR = {
    0: "Lundi", 1: "Mardi", 2: "Mercredi", 3: "Jeudi", 4: "Vendredi", 5: "Samedi", 6: "Dimanche"
}

MONTHS_FR = {
    1: "janvier", 2: "février", 3: "mars", 4: "avril", 5: "mai", 6: "juin",
    7: "juillet", 8: "août", 9: "septembre", 10: "octobre", 11: "novembre", 12: "décembre"
}

def translate_condition(code: str) -> str:
    """Traduit le code de condition météo de Meteosource en français."""
    if not code:
        return "Inconnu"
    # Normaliser le code en remplaçant les espaces par des tirets bas
    code_normalized = code.lower().replace(" ", "_")
    return WEATHER_CONDITIONS.get(code_normalized, code)

def translate_wind_direction(direction: str) -> str:
    """Traduit la direction du vent en français."""
    if not direction:
        return "Inconnue"
    return WIND_DIRECTIONS.get(direction.upper(), direction)

def get_wind_class(speed_kmh: float) -> dict:
    """Retourne la classe de l'échelle de Beaufort selon la vitesse en km/h."""
    for (low, high), info in WIND_SPEED_CLASS.items():
        if low <= speed_kmh < high:
            return info
    return {"label": "Ouragan", "class": 12}

def get_comfort_level(temp: float, humidity: float) -> dict:
    """
    Retourne le niveau de confort basé sur l'indice de confort (température et humidité).
    """
    # Algorithme simple pour déterminer le niveau de confort thermique
    # Zone de confort typique : température entre 18°C et 24°C, humidité entre 30% et 60%
    if 18 <= temp <= 24 and 30 <= humidity <= 60:
        return {"icon": "😊", "label": "CONFORTABLE"}
    elif (15 <= temp <= 27) and (20 <= humidity <= 70):
        return {"icon": "😐", "label": "ACCEPTABLE"}
    else:
        return {"icon": "😟", "label": "INCONFORTABLE"}

def format_date_fr(date_str: str) -> str:
    """
    Formate une chaîne de date ISO (ex: '2026-06-13' ou '2026-06-13T12:00:00') en français.
    Exemple : '2026-06-13' -> 'Samedi 13 juin 2026'
    """
    try:
        # Extraire la date brute
        if "T" in date_str:
            date_str = date_str.split("T")[0]
        dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        day_name = DAYS_FR[dt.weekday()]
        month_name = MONTHS_FR[dt.month]
        return f"{day_name} {dt.day} {month_name} {dt.year}"
    except Exception:
        return date_str

def format_time_fr(time_str: str) -> str:
    """
    Formatte une chaîne de temps (ex: '15:30:00' ou '2026-06-13T15:30:00') au format HH:MM.
    """
    try:
        if "T" in time_str:
            time_str = time_str.split("T")[1]
        parts = time_str.split(":")
        return f"{parts[0]}:{parts[1]}"
    except Exception:
        return time_str
