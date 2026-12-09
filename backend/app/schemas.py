from pydantic import BaseModel, Field
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str 

class BioIn(BaseModel):
    name: str
    role: Optional[str] = None
    tagline: Optional[str] = None
    description: Optional[str] = None
    email: Optional[str] = None
    location: Optional[str] = None

class skillIn(BaseModel):
    name: str 
    category: str = "Misc"
    level: int = Field(default=50, ge=0, le=100)

class projectIn(BaseModel):
    title: str
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    repo_url: Optional[str] = None
    demo_url: Optional[str] = None
    image_url: Optional[str] = None
    featured: bool = False

class ContactIn(BaseModel):
    platform: str
    url: str
    handle: Optional[str] = None

class AchievementsIn(BaseModel):
    title: str
    description: Optional[str] = None
    data_text: Optional[str] = None

class CertificationIn(BaseModel):
    title: str
    issuer: Optional[str] = None
    data_text: Optional[str] = None
    url: Optional[str] = None
