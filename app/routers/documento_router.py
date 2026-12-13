from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.documento_repository import DocumentoRepository
from app.services.documento_service import DocumentoService
from app.schemas.documento import DocumentoCreate, DocumentoUpdate, DocumentoResponse
from app.core.dependencias import usuario_actual
from typing import List, Optional
import json

# La dependencia va acá, en el router, y no endpoint por endpoint: así un
# endpoint nuevo que se agregue mañana nace protegido. Protegiendo de a uno,
# el que se olvida queda abierto y nadie lo nota hasta que es tarde.
router = APIRouter(
    prefix="/documentos",
    tags=["Documentos"],
    dependencies=[Depends(usuario_actual)],
)

def get_service(db: Session = Depends(get_db)):
    return DocumentoService(DocumentoRepository(db))

@router.get("/", response_model=List[DocumentoResponse])
def get_all(
    filtros: Optional[str] = Query(
        None,
        description='Filtros en JSON: [{"campo":"debe","op":">","valor":1000}]'
    ),
    service: DocumentoService = Depends(get_service),
):
    """
    Lista los registros. El parámetro 'filtros' llega como JSON en la
    querystring: es la forma más simple de mandar varios criterios sin
    inventar una gramática propia de URL, y el asistente de Nuxflow ya
    devuelve exactamente esa estructura.

    Un JSON mal formado se ignora y se devuelve la lista completa: preferimos
    mostrar de más que romper la pantalla.
    """
    lista_filtros = None
    if filtros:
        try:
            lista_filtros = json.loads(filtros)
            if not isinstance(lista_filtros, list):
                lista_filtros = None
        except json.JSONDecodeError:
            lista_filtros = None
    return service.get_all(lista_filtros)

@router.get("/{id}", response_model=DocumentoResponse)
def get_by_id(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)

@router.post("/", response_model=DocumentoResponse, status_code=201)
def create(data: DocumentoCreate, service: DocumentoService = Depends(get_service)):
    return service.create(data)

@router.put("/{id}", response_model=DocumentoResponse)
def update(id: int, data: DocumentoUpdate, service: DocumentoService = Depends(get_service)):
    return service.update(id, data)

@router.delete("/{id}")
def delete(id: int, service: DocumentoService = Depends(get_service)):
    return service.delete(id)