from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.mapeocolumna_repository import MapeoColumnaRepository
from app.services.mapeocolumna_service import MapeoColumnaService
from app.schemas.mapeocolumna import MapeoColumnaCreate, MapeoColumnaUpdate, MapeoColumnaResponse
from app.core.dependencias import usuario_actual
from typing import List, Optional
import json

# La dependencia va acá, en el router, y no endpoint por endpoint: así un
# endpoint nuevo que se agregue mañana nace protegido.
router = APIRouter(
    prefix="/mapeocolumnas",
    tags=["MapeoColumnas"],
    dependencies=[Depends(usuario_actual)],
)


def get_service(db: Session = Depends(get_db)):
    return MapeoColumnaService(MapeoColumnaRepository(db))


@router.get("/", response_model=List[MapeoColumnaResponse])
def get_all(
    filtros: Optional[str] = Query(
        None,
        description='Filtros en JSON: [{"campo":"debe","op":">","valor":1000}]',
    ),
    service: MapeoColumnaService = Depends(get_service),
):
    """Lista los registros; ignora filtros JSON inválidos."""
    lista_filtros = None
    if filtros:
        try:
            lista_filtros = json.loads(filtros)
            if not isinstance(lista_filtros, list):
                lista_filtros = None
        except json.JSONDecodeError:
            lista_filtros = None
    return service.get_all(lista_filtros)


@router.get("/{id}", response_model=MapeoColumnaResponse)
def get_by_id(id: int, service: MapeoColumnaService = Depends(get_service)):
    return service.get_by_id(id)


@router.post("/", response_model=MapeoColumnaResponse, status_code=201)
def create(data: MapeoColumnaCreate, service: MapeoColumnaService = Depends(get_service)):
    return service.create(data)


@router.put("/{id}", response_model=MapeoColumnaResponse)
def update(id: int, data: MapeoColumnaUpdate, service: MapeoColumnaService = Depends(get_service)):
    return service.update(id, data)


@router.delete("/{id}")
def delete(id: int, service: MapeoColumnaService = Depends(get_service)):
    return service.delete(id)
