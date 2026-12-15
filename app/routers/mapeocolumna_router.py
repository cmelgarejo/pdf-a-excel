import json
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.dependencias import usuario_actual
from app.database import get_db
from app.repositories.mapeocolumna_repository import MapeoColumnaRepository
from app.schemas.mapeocolumna import (
    MapeoColumnaCreate,
    MapeoColumnaResponse,
    MapeoColumnaUpdate,
)
from app.services.mapeocolumna_service import MapeoColumnaService

router = APIRouter(
    prefix="/mapeocolumnas",
    tags=["MapeoColumnas"],
    dependencies=[Depends(usuario_actual)],
)


def asegurar_columna_numero_grilla(db: Session) -> None:
    """Sincroniza el esquema existente con los campos usados por el modelo."""
    db.execute(text(
        "ALTER TABLE mapeocolumnas "
        "ADD COLUMN IF NOT EXISTS numero_grilla INTEGER"
    ))
    db.execute(text(
        "ALTER TABLE mapeocolumnas "
        "ADD COLUMN IF NOT EXISTS indice_grilla_pdf INTEGER"
    ))
    db.execute(text(
        "ALTER TABLE mapeocolumnas "
        "ADD COLUMN IF NOT EXISTS activo BOOLEAN DEFAULT TRUE"
    ))
    db.commit()


def get_service(db: Session = Depends(get_db)) -> MapeoColumnaService:
    asegurar_columna_numero_grilla(db)
    return MapeoColumnaService(MapeoColumnaRepository(db))


@router.get("/", response_model=List[MapeoColumnaResponse])
def get_all(
    filtros: Optional[str] = Query(
        None,
        description='Filtros en JSON: [{"campo":"debe","op":">","valor":1000}]',
    ),
    db: Session = Depends(get_db),
):
    """Lista los registros, creando campos faltantes en bases ya existentes."""
    asegurar_columna_numero_grilla(db)
    if filtros:
        try:
            parsed = json.loads(filtros)
            if not isinstance(parsed, list):
                parsed = None
        except (TypeError, json.JSONDecodeError):
            parsed = None
    resultado = db.execute(text(
        "SELECT id, nombre, columna_entrada, columna_salida, numero_grilla, "
        "indice_grilla_pdf, activo FROM mapeocolumnas ORDER BY id"
    ))
    return [dict(fila._mapping) for fila in resultado]


@router.post("/seleccion")
def validar_seleccion_columnas(data: dict, service: MapeoColumnaService = Depends(get_service)):
    """Valida las columnas elegidas frente a las grillas detectadas que envía el cliente."""
    grillas = data.get("grillas", [])
    seleccion = data.get("seleccion", [])
    if not isinstance(grillas, list):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="Las grillas deben ser una lista")
    return service.guardar_columnas_seleccionadas(grillas, seleccion)


@router.get("/{id}", response_model=MapeoColumnaResponse)
def get_by_id(id: int, service: MapeoColumnaService = Depends(get_service)):
    return service.get_by_id(id)


@router.post("/", response_model=MapeoColumnaResponse, status_code=201)
def create(
    data: MapeoColumnaCreate,
    service: MapeoColumnaService = Depends(get_service),
):
    return service.create(data)


@router.put("/{id}", response_model=MapeoColumnaResponse)
def update(
    id: int,
    data: MapeoColumnaUpdate,
    service: MapeoColumnaService = Depends(get_service),
):
    return service.update(id, data)


@router.delete("/{id}")
def delete(id: int, service: MapeoColumnaService = Depends(get_service)):
    return service.delete(id)


# Export explícito para que app.main pueda importar el router del módulo.
__all__ = ["router"]
