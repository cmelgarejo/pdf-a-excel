from pathlib import Path

import pdfplumber
from fastapi import HTTPException
from openpyxl import Workbook

from app.models.mapeocolumna import aplicar_mapeos_a_grillas


def _sanitizar_texto_excel(valor):
    """Elimina caracteres de control que Excel no admite en celdas."""
    if not isinstance(valor, str):
        return valor
    return "".join(
        caracter for caracter in valor
        if caracter in "\t\n\r" or ord(caracter) >= 32
    )


def _valor_mapeo(mapeo, campo, predeterminado=None):
    if isinstance(mapeo, dict):
        return mapeo.get(campo, predeterminado)
    return getattr(mapeo, campo, predeterminado)


def _normalizar_encabezado(valor):
    if valor is None:
        return ""
    return " ".join(str(valor).split()).casefold()


def _aplicar_mapeos_explicitos(grillas, mapeos):
    """Aplica mapeos sobre grillas numeradas desde 1, como en el formulario."""
    activos = [
        mapeo for mapeo in mapeos
        if _valor_mapeo(mapeo, "activo", True) is not False
    ]
    por_grilla = {}
    for mapeo in activos:
        indice = _valor_mapeo(mapeo, "indice_grilla_pdf")
        if indice is None:
            indice = _valor_mapeo(mapeo, "numero_grilla")
        if indice is None:
            raise HTTPException(
                status_code=422,
                detail="El mapeo activo debe especificar indice_grilla_pdf (1-based)",
            )
        try:
            indice = int(indice)
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="indice_grilla_pdf debe ser un entero 1-based")
        if indice < 1:
            raise HTTPException(status_code=422, detail="indice_grilla_pdf debe ser 1 o mayor")
        por_grilla.setdefault(indice, []).append(mapeo)

    salida = []
    for indice, mapeos_grilla in por_grilla.items():
        if indice > len(grillas) or not grillas[indice - 1]:
            raise HTTPException(
                status_code=422,
                detail=f"No existe la grilla {indice} indicada por el mapeo",
            )
        grilla = grillas[indice - 1]
        filas = [list(fila or []) for fila in grilla]
        columnas_resueltas = []
        fila_encabezado = None

        for mapeo in mapeos_grilla:
            entrada = _valor_mapeo(mapeo, "columna_entrada")
            nombre_salida = _valor_mapeo(mapeo, "columna_salida")
            if not entrada or not nombre_salida:
                raise HTTPException(status_code=422, detail="El mapeo debe definir columna_entrada y columna_salida")

            buscado = _normalizar_encabezado(entrada)
            coincidencia = None
            for numero_fila, fila in enumerate(filas):
                for numero_columna, valor in enumerate(fila):
                    if _normalizar_encabezado(valor) == buscado:
                        coincidencia = (numero_fila, numero_columna)
                        break
                if coincidencia:
                    break

            if coincidencia is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"No se resolvió la columna de entrada '{entrada}' en la grilla {indice}",
                )
            fila_encabezado = max(fila_encabezado or 0, coincidencia[0])
            columnas_resueltas.append((nombre_salida, coincidencia[1]))

        resultado = [[nombre for nombre, _ in columnas_resueltas]]
        for fila in filas[(fila_encabezado or 0) + 1:]:
            valores = [fila[columna] if columna < len(fila) else None for _, columna in columnas_resueltas]
            # No agrega filas de resumen completamente vacías.
            if any(valor is not None and str(valor).strip() for valor in valores):
                resultado.append(valores)
        salida.append(resultado)
    return salida


class PDFService:
    """Extrae grillas de PDF y genera XLSX respetando los mapeos activos."""

    def extraer_grillas(self, ruta_pdf):
        grillas = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables() or []:
                    if tabla:
                        grillas.append([list(fila or []) for fila in tabla])
        return grillas

    def _guardar_grillas(self, grillas, ruta_salida):
        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        for grilla in grillas:
            if not grilla:
                continue
            for fila in grilla:
                if isinstance(fila, (list, tuple)):
                    hoja.append([_sanitizar_texto_excel(valor) for valor in fila])
        ruta = Path(ruta_salida)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        libro.save(ruta)
        return ruta

    def _aplicar_mapeos(self, grillas, mapeos):
        if not mapeos:
            return aplicar_mapeos_a_grillas(grillas, [])
        activos = [
            mapeo for mapeo in mapeos
            if _valor_mapeo(mapeo, "activo", True) is not False
        ]
        if not activos:
            return aplicar_mapeos_a_grillas(grillas, [])
        return _aplicar_mapeos_explicitos(grillas, activos)

    def procesar_pdf(self, ruta_pdf, mapeos=None, ruta_salida=None):
        grillas = self.extraer_grillas(ruta_pdf)
        grillas_salida = self._aplicar_mapeos(grillas, mapeos or [])
        ruta = Path(ruta_salida) if ruta_salida else Path(ruta_pdf).with_suffix(".xlsx")
        return self._guardar_grillas(grillas_salida, ruta)

    def generar_excel(self, grillas, ruta_salida, mapeos=None):
        """Genera un XLSX desde grillas previamente extraídas."""
        grillas_salida = self._aplicar_mapeos(grillas, mapeos or [])
        return self._guardar_grillas(grillas_salida, ruta_salida)
