from pathlib import Path
import json
import os
import shutil
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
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

    # Se conserva exclusivamente el basename para mantener la búsqueda dentro
    # del directorio de uploads configurado, incluso con rutas históricas.
    nombre = Path(nombre_archivo).name
    ruta = directorio_subidas() / nombre
    if not ruta.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"El archivo {nombre} no está disponible en {directorio_subidas()}",
        )
    return ruta


def limpiar_texto_excel(valor: str) -> str:
    """Elimina los caracteres de control que Excel no admite en celdas."""
    return "".join(
        caracter
        for caracter in valor
        if caracter in "\t\n\r" or ord(caracter) >= 32
    )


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


@router.get("/{id}", response_model=DocumentoResponse)
def get_by_id(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)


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


@router.post("/{id}/procesar")
def procesar_documento(id: int, service: DocumentoService = Depends(get_service)):
    """Convierte el PDF asociado a Excel y devuelve el archivo generado."""
    documento = service.get_by_id(id)
    ruta_pdf = ruta_archivo_documento(documento.nombre_archivo)
    try:
        # openpyxl rechaza caracteres de control en las cadenas asignadas a
        # celdas. Limpiamos esos caracteres en el límite de escritura, mientras
        # se conserva intacto el resto del texto extraído del PDF.
        from openpyxl.cell.cell import Cell

        check_string_original = Cell.check_string

        def check_string_limpio(celda, valor):
            if isinstance(valor, str):
                valor = limpiar_texto_excel(valor)
            return check_string_original(celda, valor)

        Cell.check_string = check_string_limpio
        try:
            resultado = PDFService().convertir_pdf_a_excel(ruta_pdf)
        finally:
            Cell.check_string = check_string_original

        if isinstance(resultado, (str, Path)):
            ruta_excel = Path(resultado)
            return FileResponse(
                ruta_excel,
                media_type=MIME_XLSX,
                filename=ruta_excel.name,
            )
        return StreamingResponse(
            resultado,
            media_type=MIME_XLSX,
            headers={"Content-Disposition": f'attachment; filename="{Path(documento.nombre).stem}.xlsx"'},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudo convertir el PDF: {exc}") from exc


# Export explícito para que app.main pueda importar el router del módulo.
__all__ = ["router"]
