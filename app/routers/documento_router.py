from pathlib import Path
import json
import os
import shutil
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import text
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
MIME_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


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

    nombre = Path(nombre_archivo).name
    ruta = directorio_subidas() / nombre
    if not ruta.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"El archivo {nombre} no está disponible en {directorio_subidas()}",
        )
    return ruta


@router.get("/", response_model=List[DocumentoResponse])
def listar_documentos(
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
        raise HTTPException(status_code=400, detail="Solo se permiten archivos PDF, XLS o XLSX")

    nombre_guardado = f"{uuid.uuid4().hex}{extension}"
    destino = directorio_subidas() / nombre_guardado
    try:
        with destino.open("wb") as archivo_destino:
            shutil.copyfileobj(archivo.file, archivo_destino)
    except Exception:
        destino.unlink(missing_ok=True)
        raise
    finally:
        archivo.file.close()

    try:
        return service.create(DocumentoCreate(
            nombre=nombre or nombre_original,
            nombre_archivo=nombre_guardado,
        ))
    except Exception:
        destino.unlink(missing_ok=True)
        raise


@router.get("/{id}", response_model=DocumentoResponse)
def obtener_documento(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)


@router.put("/{id}", response_model=DocumentoResponse)
def actualizar_documento(
    id: int,
    data: DocumentoUpdate,
    service: DocumentoService = Depends(get_service),
):
    return service.update(id, data)


@router.delete("/{id}")
def eliminar_documento(id: int, service: DocumentoService = Depends(get_service)):
    return service.delete(id)


@router.get("/{id}/archivo")
def descargar_archivo(id: int, service: DocumentoService = Depends(get_service)):
    documento = service.get_by_id(id)
    ruta = ruta_archivo_documento(documento.nombre_archivo)
    return FileResponse(ruta, filename=ruta.name)


@router.post("/{id}/procesar")
def procesar_documento(
    id: int,
    db: Session = Depends(get_db),
    service: DocumentoService = Depends(get_service),
):
    documento = service.get_by_id(id)
    ruta_pdf = ruta_archivo_documento(documento.nombre_archivo)
    if ruta_pdf.suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="El documento debe ser un archivo PDF")

    # El mapeo define qué grilla del PDF se debe procesar. Se consultan ambos
    # nombres de campo para compatibilidad con mapeos guardados anteriormente.
    try:
        mapeo = db.execute(text(
            "SELECT indice_grilla_pdf, numero_grilla "
            "FROM mapeocolumnas ORDER BY id LIMIT 1"
        )).mappings().first()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="No se pudo obtener el mapeo de columnas")

    indice_grilla_pdf = None
    if mapeo:
        indice_grilla_pdf = mapeo.get("indice_grilla_pdf")
        if indice_grilla_pdf is None:
            indice_grilla_pdf = mapeo.get("numero_grilla")

    ruta_xlsx = ruta_pdf.with_suffix(".xlsx")
    try:
        PDFService.convertir_a_xlsx(
            ruta_pdf,
            ruta_xlsx,
            indice_grilla_pdf=indice_grilla_pdf,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return FileResponse(
        ruta_xlsx,
        media_type=MIME_XLSX,
        filename=ruta_xlsx.name,
    )
