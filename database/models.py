# /home/romain/Python/StationMeteo/database/models.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import relationship
from database.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    api_key = Column(String(255), nullable=True)  # Clé API météosource chiffrée
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    city_name = Column(String(100), nullable=True)
    place_id = Column(String(100), nullable=True)
    timezone = Column(String(50), default="Europe/Paris", nullable=False)
    units = Column(String(10), default="metric", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    # Relations
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    weather_caches = relationship("WeatherCache", back_populates="user", cascade="all, delete-orphan")


class UserSession(Base):
    __tablename__ = "sessions"

    id = Column(String(255), primary_key=True)  # JTI du Refresh Token ou UUID
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    refresh_token = Column(Text, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    user = relationship("User", back_populates="sessions")


class WeatherCache(Base):
    __tablename__ = "weather_cache"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    section = Column(String(50), nullable=False, index=True)  # ex: 'current', 'hourly', 'daily', 'alerts'
    data = Column(Text, nullable=False)  # Données au format JSON
    fetched_at = Column(DateTime, default=func.now(), nullable=False)
    expires_at = Column(DateTime, nullable=False)

    user = relationship("User", back_populates="weather_caches")
