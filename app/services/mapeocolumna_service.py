from fastapi import HTTPException
from app.repositories.mapeocolumna_repository import MapeoColumnaRepository
from app.schemas.mapeocolumna import MapeoColumnaCreate, MapeoColumnaUpdate
from typing import List

class MapeoColumnaService:

    def __init__(self, repository: MapeoColumnaRepository):
        self.repository = repository

    def get_all(self, filtros=None):
        return self.repository.get_all(filtros)

    def get_by_id(self, id: int):
        entity = self.repository.get_by_id(id)
        if not entity:
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return entity

    def create(self, data: MapeoColumnaCreate):
        # ═══════════ TODO: reglas de negocio al crear MapeoColumna ═══════════
        # Acá van las validaciones propias de tu dominio.
        #   Ej: validaciones de formato o de estado
        # Para rechazar: raise HTTPException(status_code=400, detail="...")
        # ════════════════════════════════════════════════════════
        return self.repository.create(data)

    def update(self, id: int, data: MapeoColumnaUpdate):
        # ═══════════ TODO: reglas de negocio al modificar MapeoColumna ═══════════
        # Ej: impedir cambios si el registro ya fue cerrado o aprobado.
        # ════════════════════════════════════════════════════════
        entity = self.repository.update(id, data)
        if not entity:
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return entity

    def delete(self, id: int):
        if not self.repository.delete(id):
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return {"message": "MapeoColumna eliminado"}