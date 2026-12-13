from fastapi import HTTPException
from app.repositories.documento_repository import DocumentoRepository
from app.schemas.documento import DocumentoCreate, DocumentoUpdate
from typing import List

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
        # ═══════════ TODO: reglas de negocio al crear Documento ═══════════
        # Acá van las validaciones propias de tu dominio.
        #   Ej: validaciones de formato o de estado
        # Para rechazar: raise HTTPException(status_code=400, detail="...")
        # ════════════════════════════════════════════════════════
        return self.repository.create(data)

    def update(self, id: int, data: DocumentoUpdate):
        # ═══════════ TODO: reglas de negocio al modificar Documento ═══════════
        # Ej: impedir cambios si el registro ya fue cerrado o aprobado.
        # ════════════════════════════════════════════════════════
        entity = self.repository.update(id, data)
        if not entity:
            raise HTTPException(status_code=404, detail="Documento no encontrado")
        return entity

    def delete(self, id: int):
        if not self.repository.delete(id):
            raise HTTPException(status_code=404, detail="Documento no encontrado")
        return {"message": "Documento eliminado"}