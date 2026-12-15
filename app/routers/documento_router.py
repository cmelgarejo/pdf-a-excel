from pathlib import Path
import json
import shutil
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form, Body
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencias import usuario_actual
from app.database import get_db
from app.models.mapeocolumna import MapeoColumna
from app.repositories.documento_repository import DocumentoRepository
from app.repositories.mapeocolumna_repository import MapeoColumnaRepository
from app.schemas.documento import DocumentoCreate, DocumentoUpdate, DocumentoResponse
from app.services.documento_service import DocumentoService
from app.services.mapeocolumna_service import MapeoColumnaService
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


def get_mapeo_service(db: Session = Depends(get_db)):
    return MapeoColumnaService(MapeoColumnaRepository(db))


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


@router.get("/{id}/archivo")
def descargar_archivo(id: int, service: DocumentoService = Depends(get_service)):
    documento = service.get_by_id(id)
    ruta = ruta_archivo_documento(documento.nombre_archivo)
    return FileResponse(ruta, filename=ruta.name)


@router.get("/{id}/descargar")
def descargar_resultado(id: int, service: DocumentoService = Depends(get_service)):
    documento = service.get_by_id(id)
    ruta = ruta_archivo_documento(documento.nombre_archivo)
    if ruta.suffix.lower() != ".xlsx":
        raise HTTPException(status_code=400, detail="El documento no es un archivo Excel procesado")
    return FileResponse(ruta, filename=ruta.name, media_type=MIME_XLSX)


@router.post("/conector-openai")
def configurar_conector_openai(data: dict = Body(...)):
    """Configura en memoria la clave usada por grillas y procesamiento LLM/AI; no la devuelve al cliente."""
    api_key = data.get("api_key")
    if not isinstance(api_key, str) or not api_key.strip():
        raise HTTPException(status_code=422, detail="La API key es obligatoria y debe ser texto no vacío")
    clave_actualizada = api_key.strip()
    try:
        settings.OPENAI_API_KEY = clave_actualizada
    except Exception as error:
        raise HTTPException(status_code=500, detail="No se pudo actualizar la configuración de OpenAI") from error
    if settings.OPENAI_API_KEY != clave_actualizada:
        raise HTTPException(status_code=500, detail="No se pudo actualizar la configuración de OpenAI")
    return {"configurado": True}


@router.post("/{id}/grillas")
def obtener_grillas_documento(
    id: int,
    service: DocumentoService = Depends(get_service),
):
    """Devuelve los índices y encabezados detectados en las grillas del PDF."""
    documento = service.get_by_id(id)
    ruta_pdf = ruta_archivo_documento(documento.nombre_archivo)
    if ruta_pdf.suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="El documento asociado no es un PDF")

    # Mantener la detección centralizada en PDFService para que la respuesta
    # incluya los encabezados normalizados, no solo el conteo de columnas.
    pdf_service = PDFService()
    grillas = pdf_service.consultar_grillas(ruta_pdf)
    if settings.OPENAI_API_KEY:
        try:
            instrucciones = pdf_service.generar_instrucciones_visuales(ruta_pdf, settings.OPENAI_API_KEY)
            grillas = pdf_service.aplicar_instrucciones_visuales(ruta_pdf, instrucciones, grillas)
        except Exception as error:
            # Mantener disponible la extracción convencional si el conector o
            # el modelo no puede analizar una página del documento.
            grillas = pdf_service.consultar_grillas(ruta_pdf)
    # La respuesta incluye encabezados y filas de muestra para que el frontend
    # pueda presentar una vista previa y permitir elegir grillas y columnas.
    return grillas


@router.post("/{id}/procesar")
def procesar_documento(
    id: int,
    db: Session = Depends(get_db),
    service: DocumentoService = Depends(get_service),
):
    """Procesa el PDF asociado y devuelve el Excel generado.

    Se delega el procesamiento a DocumentoService, que resuelve el método
    disponible en PDFService (procesar/procesar_pdf) para mantener compatible
    el cableado con ambas interfaces.
    """
    documento = service.get_by_id(id)
    ruta_pdf = ruta_archivo_documento(documento.nombre_archivo)
    if ruta_pdf.suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="El documento asociado no es un PDF")

    mapeos = db.query(MapeoColumna).filter(MapeoColumna.activo.is_(True)).order_by(MapeoColumna.id).all()
    if not mapeos:
        raise HTTPException(status_code=422, detail="No hay mapeos de columnas activos")

    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY no está configurada")

    ruta_salida = ruta_pdf.with_suffix(".xlsx")
    pdf_service = PDFService()
    instrucciones = pdf_service.generar_instrucciones_visuales(
        ruta_pdf, settings.OPENAI_API_KEY
    )
    grillas = pdf_service.aplicar_instrucciones_visuales(
        ruta_pdf, instrucciones, pdf_service.consultar_grillas(ruta_pdf)
    )
    columnas_extraidas = [grilla.get("columnas", []) for grilla in grillas]
    resultado = pdf_service.procesar_pdf(
        ruta_pdf,
        mapeos,
        ruta_salida,
        api_key=settings.OPENAI_API_KEY,
        grillas_visuales=grillas,
    )
    ruta_resultado = Path(resultado)
    # Devolver explícitamente las columnas interpretadas visualmente sin
    # incluir credenciales ni configuración del servidor en la respuesta.
    headers = {
        "X-Columnas-Extraidas": json.dumps(columnas_extraidas, ensure_ascii=False),
        "X-Resultado-Procesamiento": ruta_resultado.name,
        "Access-Control-Expose-Headers": "X-Columnas-Extraidas, X-Resultado-Procesamiento",
    }
    return FileResponse(
        ruta_resultado,
        filename=ruta_resultado.name,
        media_type=MIME_XLSX,
        headers=headers,
    )


@router.get("/{id}", response_model=DocumentoResponse)
def obtener_documento(id: int, service: DocumentoService = Depends(get_service)):
    return service.get_by_id(id)


@router.post("/", response_model=DocumentoResponse, status_code=201)
def crear_documento(data: DocumentoCreate, service: DocumentoService = Depends(get_service)):
    return service.create(data)


@router.put("/{id}", response_model=DocumentoResponse)
def actualizar_documento(
    id: int,
    data: DocumentoUpdate,
    service: DocumentoService = Depends(get_service),
):
    return service.update(id, data)


@router.delete("/{id}")
def eliminar_documento(id: int, service: DocumentoService = Depends(get_service)):
    documento = service.get_by_id(id)
    resultado = service.delete(id)
    if documento.nombre_archivo:
        ruta = directorio_subidas() / Path(documento.nombre_archivo).name
        ruta.unlink(missing_ok=True)
        ruta.with_suffix(".xlsx").unlink(missing_ok=True)
    return resultado


__all__ = ["router"]
