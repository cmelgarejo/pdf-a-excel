from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.documento_repository import DocumentoRepository
from app.services.documento_service import DocumentoService
from app.schemas.documento import DocumentoCreate, DocumentoUpdate, DocumentoResponse
from app.core.dependencias import usuario_actual
from typing import List, Optional
from pathlib import Path
from io import BytesIO
import json
import shutil

# La dependencia va acá, en el router, y no endpoint por endpoint: así un
# endpoint nuevo que se agregue mañana nace protegido.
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
    """Guarda el archivo recibido y crea el Documento con su ruta asociada."""
    if not archivo.filename:
        raise HTTPException(status_code=400, detail="El archivo no tiene nombre")

    nombre_original = Path(archivo.filename).name
    directorio = Path(__file__).resolve().parents[2] / "uploads"
    directorio.mkdir(parents=True, exist_ok=True)
    ruta_archivo = directorio / nombre_original

    # Evita sobrescribir un archivo que ya se haya cargado con el mismo nombre.
    if ruta_archivo.exists():
        ruta_archivo = directorio / f"{ruta_archivo.stem}_{__import__('uuid').uuid4().hex}{ruta_archivo.suffix}"

    try:
        with ruta_archivo.open("wb") as destino:
            shutil.copyfileobj(archivo.file, destino)
        documento = service.create(
            DocumentoCreate(
                nombre=nombre or Path(nombre_original).stem,
                nombre_archivo=str(ruta_archivo),
            )
        )
    except Exception:
        ruta_archivo.unlink(missing_ok=True)
        raise
    finally:
        archivo.file.close()

    return documento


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
def procesar(id: int, service: DocumentoService = Depends(get_service)):
    """Extrae las tablas del PDF asociado y las devuelve como un archivo Excel."""
    documento = service.get_by_id(id)
    nombre_archivo = getattr(documento, "nombre_archivo", None)
    if not nombre_archivo:
        raise HTTPException(
            status_code=404,
            detail="El documento no tiene un archivo asociado",
        )

    ruta = Path(nombre_archivo)
    if not ruta.is_absolute():
        raiz_proyecto = Path(__file__).resolve().parents[2]
        candidatos = (raiz_proyecto / ruta, raiz_proyecto / "uploads" / ruta.name)
        ruta = next(
            (candidato for candidato in candidatos if candidato.is_file()),
            candidatos[0],
        )
    if not ruta.is_file():
        raise HTTPException(
            status_code=404,
            detail="No se encontró el archivo del documento",
        )

    try:
        import pdfplumber
        from openpyxl import Workbook

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        filas_escritas = 0
        with pdfplumber.open(ruta) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables() or []:
                    for fila in tabla:
                        hoja.append([valor if valor is not None else "" for valor in fila])
                        filas_escritas += 1

        if not filas_escritas:
            raise HTTPException(
                status_code=422,
                detail="No se encontraron tablas en el archivo PDF",
            )

        salida = BytesIO()
        libro.save(salida)
        salida.seek(0)
        nombre_salida = f"{Path(nombre_archivo).stem}.xlsx"
        return StreamingResponse(
            salida,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{nombre_salida}"'},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error al procesar el PDF: {exc}") from exc
