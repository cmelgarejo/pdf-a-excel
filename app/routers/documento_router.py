from fastapi import APIRouter, Depends, Query, HTTPException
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

@router.post("/{id}/procesar")
def procesar(id: int, service: DocumentoService = Depends(get_service)):
    """Extrae las tablas del PDF asociado y las devuelve como un archivo Excel."""
    documento = service.get_by_id(id)
    nombre_archivo = getattr(documento, "nombre_archivo", None)
    if not nombre_archivo:
        raise HTTPException(status_code=404, detail="El documento no tiene un archivo asociado")

    # Los nombres almacenados suelen ser relativos al directorio de cargas.
    # Se permite también una ruta absoluta si ésa es la que guarda el documento.
    ruta = Path(nombre_archivo)
    if not ruta.is_absolute():
        raiz_proyecto = Path(__file__).resolve().parents[2]
        candidatos = (raiz_proyecto / ruta, raiz_proyecto / "uploads" / ruta.name)
        ruta = next((candidato for candidato in candidatos if candidato.is_file()), candidatos[0])
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail="No se encontró el archivo del documento")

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
            raise HTTPException(status_code=422, detail="No se encontraron tablas en el archivo PDF")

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
    except ImportError as exc:
        raise HTTPException(status_code=500, detail="Falta instalar pdfplumber y openpyxl para procesar el documento") from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail="No se pudo procesar el archivo del documento") from exc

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
