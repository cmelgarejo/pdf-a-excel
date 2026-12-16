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
            and (
                _campo(mapeo, "indice_grilla_pdf") is not None
                or _campo(mapeo, "numero_grilla") is not None
            )
        ]

    def filtrar_columnas_seleccionadas(self, grillas, seleccion):
        """Devuelve las columnas elegidas de las grillas detectadas para la vista de mapeo."""
        if not isinstance(seleccion, list):
            raise HTTPException(status_code=422, detail="La selección debe ser una lista")
        resultado = []
        por_indice = {grilla.get("indice"): grilla for grilla in grillas}
        for elemento in seleccion:
            if not isinstance(elemento, dict):
                raise HTTPException(status_code=422, detail="Cada selección debe indicar grilla y columna")
            grilla = por_indice.get(elemento.get("indice_grilla_pdf"))
            columna = elemento.get("columna")
            if grilla is None or not isinstance(columna, int) or isinstance(columna, bool):
                raise HTTPException(status_code=422, detail="La grilla o columna seleccionada no es válida")
            columnas = grilla.get("columnas", [])
            if columna < 0 or columna >= len(columnas):
                raise HTTPException(status_code=422, detail="La columna seleccionada no existe")
            resultado.append({
                "indice_grilla_pdf": grilla["indice"],
                "columna": columna,
                "encabezado": columnas[columna],
            })
        return resultado

    def guardar_columnas_seleccionadas(self, grillas, seleccion):
        """Valida y persiste las columnas elegidas como mapeos reutilizables."""
        columnas = self.filtrar_columnas_seleccionadas(grillas, seleccion)
        guardadas = []
        for columna in columnas:
            encabezado = str(columna.get("encabezado") or "").strip()
            if not encabezado:
                encabezado = f"Columna {columna['columna'] + 1}"
            guardadas.append(self.repository.create(MapeoColumnaCreate(
                nombre=encabezado,
                columna_entrada=encabezado,
                columna_salida=encabezado,
                indice_grilla_pdf=columna["indice_grilla_pdf"],
                numero_grilla=columna["indice_grilla_pdf"],
            )))
        return guardadas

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
