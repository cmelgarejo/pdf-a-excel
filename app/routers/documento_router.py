from pathlib import Path
import json
import os
import shutil
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencias import usuario_actual
from app.database import get_db
from app.repositories.documento_repository import DocumentoRepository
from app.schemas.documento import DocumentoCreate, DocumentoUpdate, DocumentoResponse
from app.services.documento_service import DocumentoService
from app.services.pdf_service import PDFService

router = APIRouter(
    prefix="/documentos",
    tags=["Documentos"],
    dependencies=[Depends(usuario_actual)],
)

TIPOS_PERMITIDOS = {".pdf", ".xls", ".xlsx"}


def get_service(db: Session = Depends(get_db)):
    return DocumentoService(DocumentoRepository(db))


def directorio_subidas() -> Path:
    """Resuelve UPLOAD_DIR y lo crea si todavía no existe."""
    directorio = Path(settings.UPLOAD_DIR)
    if not directorio.is_absolute():
        base = Path(__file__).resolve().parents[2]
        directorio = base / directorio
    directorio.mkdir(parents=True, exist_ok=True)
    return directorio


def ruta_archivo_documento(nombre_archivo: Optional[str]) -> Path:
    """Resuelve el archivo asociado dentro de UPLOAD_DIR, sin depender del cwd."""
    if not nombre_archivo:
        raise HTTPException(status_code=404, detail="El documento no tiene un archivo asociado")

    # La base puede contener nombres nuevos o rutas históricas completas.
    # Se conserva exclusivamente el basename para mantener la búsqueda dentro
    # del directorio de uploads configurado.
    nombre = Path(nombre_archivo).name
    ruta = directorio_subidas() / nombre
    if not ruta.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"El archivo {nombre} no está disponible en {directorio_subidas()}",
        )
    return ruta


@router.get("/", response_model=List[DocumentoResponse])
def get_all(
    filtros: Optional[str] = Query(
        None,
        description='Filtros en JSON: [{"campo":"debe","op":">","valor":1000}]',
    ),
    service: DocumentoService = Depends(get_service),
):
    """Lista documentos; ignora filtros JSON inválidos."""
    lista_filtros = None
    if filtros:
        try:
            lista_filtros = json.loads(filtros)
            if not isinstance(lista_filtros, list):
                lista_filtros = None
        except json.JSONDecodeError:
            lista_filtros = None
    return service.get_all(lista_filtros)


@router.post("/subir", response_model=DocumentoResponse, status_code=201)
def subir_archivo(
    archivo: UploadFile = File(...),
    nombre: Optional[str] = Form(None),
    service: DocumentoService = Depends(get_service),
):
    """Persiste un PDF o Excel en UPLOAD_DIR y registra su nombre de archivo."""
    if not archivo.filename:
        raise HTTPException(status_code=400, detail="El archivo no tiene nombre")

    nombre_original = Path(archivo.filename).name
    extension = Path(nombre_original).suffix.lower()
    if extension not in TIPOS_PERMITIDOS:
        raise HTTPException(status_code=415, detail="Solo se permiten archivos PDF, XLS y XLSX")

    directorio = directorio_subidas()
    ruta_archivo = directorio / f"{uuid.uuid4().hex}{extension}"
    ruta_temporal = directorio / f".{uuid.uuid4().hex}.tmp"

    try:
        with ruta_temporal.open("xb") as destino:
            shutil.copyfileobj(archivo.file, destino)
            destino.flush()
            os.fsync(destino.fileno())
        ruta_temporal.replace(ruta_archivo)

        return service.create(
            DocumentoCreate(
                nombre=(nombre or Path(nombre_original).stem).strip() or Path(nombre_original).stem,
                nombre_archivo=ruta_archivo.name,
            )
        )
    except Exception:
        ruta_temporal.unlink(missing_ok=True)
        ruta_archivo.unlink(missing_ok=True)
        raise
    finally:
        archivo.file.close()


@router.get("/{id}", response_model=DocumentoResponse)
def get_by_id(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)


@router.post("/{id}/procesar")
def procesar_documento(id: int, service: DocumentoService = Depends(get_service)):
    """Procesa el PDF asociado, leyéndolo desde UPLOAD_DIR/nombre_archivo."""
    documento = service.get_by_id(id)
    ruta_pdf = ruta_archivo_documento(getattr(documento, "nombre_archivo", None))
    if ruta_pdf.suffix.lower() != ".pdf":
        raise HTTPException(status_code=415, detail="El archivo asociado no es un PDF")
    try:
        return PDFService().procesar_pdf(ruta_pdf)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="El PDF asociado no está disponible en UPLOAD_DIR")


@router.get("/{id}/archivo")
def descargar_archivo(id: int, service: DocumentoService = Depends(get_service)):
    documento = service.get_by_id(id)
    ruta = ruta_archivo_documento(getattr(documento, "nombre_archivo", None))
    return FileResponse(ruta, filename=ruta.name)


@router.post("/", response_model=DocumentoResponse, status_code=201)
def create(data: DocumentoCreate, service: DocumentoService = Depends(get_service)):
    return service.create(data)


@router.put("/{id}", response_model=DocumentoResponse)
def update(
    id: int,
    data: DocumentoUpdate,
    service: DocumentoService = Depends(get_service),
):
    return service.update(id, data)


@router.delete("/{id}")
def delete(id: int, service: DocumentoService = Depends(get_service)):
    return service.delete(id)


__all__ = ["router"]
