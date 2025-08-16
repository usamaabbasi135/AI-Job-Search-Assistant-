from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional

class EducationItem(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[int] = None

class Locations(BaseModel):
    current: Optional[str] = None
    preferred: List[str] = []

class Profile(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    years_experience: Optional[float] = Field(None, ge=0)
    skills: List[str] = []
    tools: List[str] = []
    industries: List[str] = []
    education: List[EducationItem] = []
    locations: Locations = Locations()
    summary: Optional[str] = None
