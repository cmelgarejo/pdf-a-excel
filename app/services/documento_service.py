from typing import List

from fastapi import HTTPException

from app.repositories.documento_repository import DocumentoRepository
from app.schemas.documento import DocumentoCreate, DocumentoUpdate
from app.services.pdf_service import PDFService


class DocumentoService:
    def __init__(self, repository: DocumentoRepository):
        self.repository = repository

    def get_all(self, filtros=None):
        return self.repository.get_all(filtros)

    def get_by_id(self, id: int):
        entity = self.repository.get_by_id(id)
        if not entity:
            raise HTTPException(status_code=404, detail="Documento no encontrado")
        return entity

    def create(self, data: DocumentoCreate):
        return self.repository.create(data)

    def update(self, id: int, data: DocumentoUpdate):
        entity = self.repository.update(id, data)
        if not entity:
            raise HTTPException(status_code=404, detail="Documento no encontrado")
        return entity

    def delete(self, id: int):
        if not self.repository.delete(id):
            raise HTTPException(status_code=404, detail="Documento no encontrado")
        return {"message": "Documento eliminado"}

    def procesar_pdf(self, ruta_pdf, mapeos, ruta_salida=None, api_key=None, grillas_visuales=None):
        """Procesa un PDF usando la interfaz disponible en PDFService.

        Se prioriza ``procesar_pdf``, que es la operación pública usada por el
        flujo de documentos. El fallback permite implementaciones que exponen
        solamente ``procesar`` y evita que un alias ``procesar`` incompleto
        intente llamar a un método ``procesar_pdf`` inexistente.
        """
        pdf_service = PDFService()
        procesar_pdf = getattr(pdf_service, "procesar_pdf", None)
        if callable(procesar_pdf):
            return procesar_pdf(
                ruta_pdf,
                mapeos,
                ruta_salida,
                api_key=api_key,
                grillas_visuales=grillas_visuales,
            )

        procesar = getattr(pdf_service, "procesar", None)
        if callable(procesar):
            return procesar(ruta_pdf, mapeos, ruta_salida)

        raise HTTPException(
            status_code=500,
            detail="PDFService no tiene un método disponible para procesar el PDF",
        )
