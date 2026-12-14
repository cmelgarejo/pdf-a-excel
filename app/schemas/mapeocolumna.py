from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class MapeoColumnaCreate(BaseModel):
    nombre: str
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None


class MapeoColumnaUpdate(BaseModel):
    nombre: Optional[str] = None
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None


class MapeoColumnaResponse(BaseModel):
    id: int
    nombre: str
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None
    activo: bool
    creado_en: Optional[datetime] = None
    actualizado_en: Optional[datetime] = None

    class Config:
        orm_mode = True
