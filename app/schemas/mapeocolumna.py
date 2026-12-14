from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MapeoColumnaBase(BaseModel):
    nombre: str
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None
    indice_grilla_pdf: Optional[int] = Field(default=None, ge=1)
    numero_grilla: Optional[int] = Field(default=None, ge=1)


class MapeoColumnaCreate(MapeoColumnaBase):
    pass


class MapeoColumnaUpdate(BaseModel):
    nombre: Optional[str] = None
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None
    indice_grilla_pdf: Optional[int] = Field(default=None, ge=1)
    numero_grilla: Optional[int] = Field(default=None, ge=1)


class MapeoColumnaResponse(MapeoColumnaBase):
    id: int
    activo: Optional[bool] = True

    model_config = ConfigDict(from_attributes=True)
