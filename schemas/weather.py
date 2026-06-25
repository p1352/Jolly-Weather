# /home/romain/Python/StationMeteo/schemas/weather.py
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class PlaceResponse(BaseModel):
    place_id: str
    name: str
    country: str
    lat: str
    lon: str

class WeatherDataResponse(BaseModel):
    # Ce schéma peut encapsuler les données météo renvoyées au client.
    # Pour s'adapter aux données riches de Meteosource, on peut utiliser des champs flexibles.
    current: Dict[str, Any]
    hourly: List[Dict[str, Any]]
    daily: List[Dict[str, Any]]
    alerts: List[Dict[str, Any]]
    source: str = "meteosource.com"
    cached: bool = False
    fetched_at: str
