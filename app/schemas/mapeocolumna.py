from typing import Optional

from pydantic import BaseModel, Field, validator


class MapeoColumnaBase(BaseModel):
    nombre: str
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None
    indice_grilla_pdf: Optional[int] = Field(default=None, ge=1)
    numero_grilla: Optional[int] = Field(default=None, ge=1)

    @validator("indice_grilla_pdf", "numero_grilla")
    def validar_indice_grilla_pdf(cls, valor):
        if valor is not None and valor < 1:
            raise ValueError("El índice de grilla PDF debe ser 1 o mayor")
        return valor


class MapeoColumnaCreate(MapeoColumnaBase):
    pass


class MapeoColumnaUpdate(BaseModel):
    nombre: Optional[str] = None
    columna_entrada: Optional[str] = None
    columna_salida: Optional[str] = None
    indice_grilla_pdf: Optional[int] = Field(default=None, ge=1)
    numero_grilla: Optional[int] = Field(default=None, ge=1)

    @validator("indice_grilla_pdf", "numero_grilla")
    def validar_indice_grilla_pdf(cls, valor):
        if valor is not None and valor < 1:
            raise ValueError("El índice de grilla PDF debe ser 1 o mayor")
        return valor


class MapeoColumnaResponse(MapeoColumnaBase):
    id: int

    class Config:
        orm_mode = True
