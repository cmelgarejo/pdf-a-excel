from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class DocumentoBase(BaseModel):
    nombre: str
    nombre_archivo: Optional[str] = None

class DocumentoCreate(DocumentoBase):
    pass

class DocumentoUpdate(BaseModel):
    nombre: Optional[str] = None
    nombre_archivo: Optional[str] = None

class DocumentoResponse(DocumentoBase):
    id: int
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True