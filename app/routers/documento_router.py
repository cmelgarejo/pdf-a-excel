from pathlib import Path
import json
import shutil
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form, Body
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from sqlalchemy.orm import Session

from app.core.config import actualizar_openai_api_key, obtener_openai_api_key, settings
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
def clave_openai_actual() -> Optional[str]:
    """Devuelve la clave actual, o None si OpenAI no está configurado."""
    try:
        return obtener_openai_api_key()
    except HTTPException as error:
        if "OPENAI_API_KEY no está configurada" in str(error.detail):
            return None
        raise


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


@router.get(
    "/demo-mapeo",
    response_class=FileResponse,
    summary="Descargar PDF de ejemplo con grillas para mapeo",
    description="Genera y descarga un PDF con grillas de ventas y clientes para probar la demo de mapeo.",
)
def descargar_pdf_demo_mapeo():
    """Genera y descarga un PDF de ejemplo con grillas para la demo de mapeo."""
    nombre_demo = f"demo-grillas-mapeo-{uuid.uuid4().hex}.pdf"
    ruta_demo = PDFService().generar_pdf_demo_grillas(directorio_subidas() / nombre_demo)
    return FileResponse(
        ruta_demo,
        filename="demo-grillas-mapeo.pdf",
        media_type="application/pdf",
        headers={
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "X-Demo-Grillas": "2",
            "Access-Control-Expose-Headers": "X-Demo-Grillas",
        },
        background=BackgroundTask(ruta_demo.unlink, missing_ok=True),
    )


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
    if not isinstance(data, dict):
        raise HTTPException(status_code=422, detail="El cuerpo debe ser un objeto JSON con api_key")
    api_key = data.get("api_key")
    if not isinstance(api_key, str) or not api_key.strip():
        raise HTTPException(status_code=422, detail="La API key es obligatoria y debe ser texto no vacío")
    actualizar_openai_api_key(api_key.strip())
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

    # Centralizar la combinación de detecciones visuales y convencionales
    # para que una respuesta vacía de la IA no oculte tablas del PDF.
    pdf_service = PDFService()
    grillas = pdf_service.detectar_grillas(ruta_pdf, clave_openai_actual())
    # La respuesta incluye encabezados y filas de muestra para que el frontend
    # pueda presentar una vista previa y permitir elegir grillas y columnas.
    return grillas


@router.post("/{id}/procesar")
def procesar_documento(
    id: int,
    service: DocumentoService = Depends(get_service),
    mapeo_service: MapeoColumnaService = Depends(get_mapeo_service),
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

    mapeos = mapeo_service.get_mapeos_para_procesamiento()
    if not mapeos:
        raise HTTPException(status_code=422, detail="No hay mapeos de columnas activos con origen y destino configurados")

    # OpenAI mejora la detección visual, pero los mapeos pueden procesarse
    # usando las grillas convencionales aunque no haya una API key configurada.
    api_key = clave_openai_actual()

    ruta_salida = ruta_pdf.with_suffix(".xlsx")
    pdf_service = PDFService()
    # Usar el flujo centralizado para que una respuesta visual vacía o fallida
    # conserve las grillas convencionales detectadas en el PDF.
    grillas = pdf_service.detectar_grillas(ruta_pdf, api_key)
    columnas_extraidas = [grilla.get("columnas", []) for grilla in grillas]
    resultado = service.procesar_pdf(
        ruta_pdf,
        mapeos,
        ruta_salida,
        api_key=api_key,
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
