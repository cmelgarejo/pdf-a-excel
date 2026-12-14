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


def get_service(db: Session = Depends(get_db)) -> MapeoColumnaService:
    return MapeoColumnaService(MapeoColumnaRepository(db))


@router.get("/", response_model=List[MapeoColumnaResponse])
def get_all(
    filtros: Optional[str] = Query(
        None,
        description='Filtros en JSON: [{"campo":"debe","op":">","valor":1000}]',
    ),
    db: Session = Depends(get_db),
):
    """Lista los registros usando únicamente las columnas presentes en la tabla."""
    # La columna indice_grilla_pdf no existe en la base de datos. Evitar el
    # SELECT * implícito de SQLAlchemy: seleccionamos explícitamente los campos
    # persistidos definidos para MapeoColumna.
    resultado = db.execute(text(
        "SELECT id, nombre, columna_entrada, columna_salida, numero_grilla "
        "FROM mapeocolumnas ORDER BY id"
    ))
    return [dict(fila._mapping) for fila in resultado]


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
