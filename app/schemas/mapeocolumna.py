from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class MapeoColumnaBase(BaseModel):
    nombre: str

class MapeoColumnaCreate(MapeoColumnaBase):
    pass

class MapeoColumnaUpdate(BaseModel):
    nombre: Optional[str] = None

class MapeoColumnaResponse(MapeoColumnaBase):
    id: int
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True