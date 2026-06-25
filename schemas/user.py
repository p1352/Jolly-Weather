# /home/romain/Python/StationMeteo/schemas/user.py
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)

class ApiKeyUpdate(BaseModel):
    api_key: str

class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
    city_name: str
    place_id: Optional[str] = None

class PreferencesUpdate(BaseModel):
    units: str = Field(..., pattern="^(metric|imperial)$")
    timezone: str

class SettingsSave(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    units: str = Field(..., pattern="^(metric|imperial)$")
    timezone: str
    
    class Config:
        extra = "ignore"

class UserResponse(UserBase):
    id: int
    api_key: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city_name: Optional[str] = None
    place_id: Optional[str] = None
    timezone: str
    units: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
