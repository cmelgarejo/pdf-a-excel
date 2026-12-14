from app.core.config import settings
from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.documento_repository import DocumentoRepository
from app.services.documento_service import DocumentoService
from app.services.pdf_service import PDFService
from app.schemas.documento import DocumentoCreate, DocumentoUpdate, DocumentoResponse
from app.core.dependencias import usuario_actual
from typing import List, Optional
from pathlib import Path
import json
import os
import shutil
import uuid

router = APIRouter(
    prefix="/documentos",
    tags=["Documentos"],
    dependencies=[Depends(usuario_actual)],
)

TIPOS_PERMITIDOS = {".pdf", ".xls", ".xlsx"}


def get_service(db: Session = Depends(get_db)):
    return DocumentoService(DocumentoRepository(db))


def directorio_subidas() -> Path:
    """Resuelve el directorio configurado para que los archivos queden en disco."""
    base = Path(__file__).resolve().parents[2]
    directorio = Path(settings.UPLOAD_DIR)
    if not directorio.is_absolute():
        directorio = base / directorio
    directorio.mkdir(parents=True, exist_ok=True)
    return directorio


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
    """Persiste un PDF o Excel en el directorio de uploads y registra su ruta."""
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

        documento = service.create(
            DocumentoCreate(
                nombre=(nombre or Path(nombre_original).stem).strip() or Path(nombre_original).stem,
                nombre_archivo=str(ruta_archivo),
            )
        )
        return documento
    except Exception:
        ruta_temporal.unlink(missing_ok=True)
        ruta_archivo.unlink(missing_ok=True)
        raise
    finally:
        archivo.file.close()


@router.get("/{id}/archivo")
def descargar_archivo(id: int, service: DocumentoService = Depends(get_service)):
    """Descarga el archivo guardado para un documento."""
    documento = service.get_by_id(id)
    ruta = Path(documento.nombre_archivo or "")
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail="El archivo asociado no está disponible")
    return FileResponse(path=ruta, filename=ruta.name, media_type="application/octet-stream")


@router.post("/{id}/procesar")
def procesar(id: int, service: DocumentoService = Depends(get_service)):
    """Extrae las tablas de un PDF y devuelve el resultado como archivo XLSX."""
    documento = service.get_by_id(id)
    ruta_pdf = Path(documento.nombre_archivo or "")
    contenido = PDFService.convertir_a_xlsx(ruta_pdf)
    nombre_salida = f"{Path(ruta_pdf.name).stem}.xlsx"
    return StreamingResponse(
        contenido,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{nombre_salida}"'},
    )


@router.get("/{id}", response_model=DocumentoResponse)
def get_by_id(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)


@router.put("/{id}", response_model=DocumentoResponse)
def update(id: int, data: DocumentoUpdate, service: DocumentoService = Depends(get_service)):
    return service.update(id, data)


@router.delete("/{id}")
def delete(id: int, service: DocumentoService = Depends(get_service)):
    return service.delete(id)
