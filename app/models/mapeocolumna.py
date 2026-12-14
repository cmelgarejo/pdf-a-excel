from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base


class MapeoColumna(Base):
    __tablename__ = "mapeocolumnas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    columna_entrada = Column(String)
    columna_salida = Column(String)
    indice_grilla_pdf = Column(Integer)
    numero_grilla = Column(Integer)
    activo = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())


def aplicar_mapeos_a_grillas(grillas, mapeos):
    """Aplica mapeos activos a las filas extraídas, agrupados por grilla.

    Cada grilla puede ser una lista de filas (listas/tuplas o diccionarios).
    Los números de grilla e índices de columna se consideran basados en 1;
    si no se especifica índice, se busca la columna por su encabezado.
    El resultado conserva el orden de las filas y usa los nombres de salida
    como claves de cada fila.
    """
    resultado = []

    for numero_grilla, filas in enumerate(grillas or [], start=1):
        mapeos_grilla = [
            mapeo
            for mapeo in (mapeos or [])
            if getattr(mapeo, "activo", True) is not False
            and getattr(mapeo, "numero_grilla", None) in (None, numero_grilla)
            and getattr(mapeo, "columna_salida", None)
        ]

        filas_mapeadas = []
        for fila in filas or []:
            fila_mapeada = {}
            for mapeo in mapeos_grilla:
                entrada = getattr(mapeo, "columna_entrada", None)
                if entrada is None:
                    continue

                indice = getattr(mapeo, "indice_grilla_pdf", None)
                if isinstance(fila, dict):
                    if indice is not None:
                        valor = fila.get(indice - 1)
                        if valor is None:
                            valor = fila.get(str(indice))
                    else:
                        valor = fila.get(entrada)
                elif isinstance(fila, (list, tuple)):
                    if indice is not None:
                        posicion = indice - 1
                        valor = fila[posicion] if 0 <= posicion < len(fila) else None
                    else:
                        encabezados = grillas[numero_grilla - 1][0] if grillas[numero_grilla - 1] else []
                        encabezados = list(encabezados.keys()) if isinstance(encabezados, dict) else encabezados
                        try:
                            posicion = list(encabezados).index(entrada)
                            valor = fila[posicion] if posicion < len(fila) else None
                        except ValueError:
                            valor = None
                else:
                    continue

                fila_mapeada[mapeo.columna_salida] = valor
            filas_mapeadas.append(fila_mapeada)

        resultado.append(filas_mapeadas)

    return resultado
