from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict

class CityCreate(BaseModel):
    name: str

class CityResponse(BaseModel):
    id: str
    name: str
    data: Dict
    created_at: datetime

    class Config:
        orm_mode = True

class CaseResponse(BaseModel):
    id: str
    city_id: str
    type: str
    title: str
    description: str
    difficulty: str
    status: str
    data: Dict
    created_at: datetime

    class Config:
        orm_mode = True

class EvidenceResponse(BaseModel):
    id: str
    case_id: str
    name: str
    type: str
    level: int
    description: str
    data: Dict
    discovered: bool
    created_at: datetime

    class Config:
        orm_mode = True

class NPCResponse(BaseModel):
    id: str
    case_id: str
    name: str
    role: str
    data: Dict
    revealed: bool
    created_at: datetime

    class Config:
        orm_mode = True