from typing import List

from fastapi import HTTPException

from app.repositories.mapeocolumna_repository import MapeoColumnaRepository
from app.schemas.mapeocolumna import MapeoColumnaCreate, MapeoColumnaUpdate


def _campo(mapeo, nombre, predeterminado=None):
    if isinstance(mapeo, dict):
        return mapeo.get(nombre, predeterminado)
    return getattr(mapeo, nombre, predeterminado)


class MapeoColumnaService:
    def __init__(self, repository: MapeoColumnaRepository):
        self.repository = repository

    def get_all(self, filtros=None):
        return self.repository.get_all(filtros)

    def get_mapeos_activos(self) -> List:
        """Devuelve mapeos utilizables, incluyendo registros legacy activos."""
        mapeos = self.repository.get_all() or []
        activos = []
        valores_inactivos = {"false", "0", "no", "inactivo", ""}
        valores_activos = {"true", "1", "yes", "si", "sí", "activo"}

        for mapeo in mapeos:
            activo = _campo(mapeo, "activo")
            if activo is None:
                activos.append(mapeo)
            elif isinstance(activo, str):
                normalizado = activo.strip().lower()
                if normalizado in valores_activos or normalizado not in valores_inactivos:
                    activos.append(mapeo)
            elif activo is not False and activo != 0:
                activos.append(mapeo)
        return activos

    def get_mapeos_para_procesamiento(self) -> List:
        """Obtiene los mapeos activos que tienen origen y destino configurados."""
        return [
            mapeo for mapeo in self.get_mapeos_activos()
            if _campo(mapeo, "columna_entrada") is not None
            and str(_campo(mapeo, "columna_salida") or "").strip()
        ]

    def get_by_id(self, id: int):
        entity = self.repository.get_by_id(id)
        if not entity:
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return entity

    def create(self, data: MapeoColumnaCreate):
        return self.repository.create(data)

    def update(self, id: int, data: MapeoColumnaUpdate):
        entity = self.repository.update(id, data)
        if not entity:
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return entity

    def delete(self, id: int):
        if not self.repository.delete(id):
            raise HTTPException(status_code=404, detail="MapeoColumna no encontrado")
        return {"message": "MapeoColumna eliminado"}
