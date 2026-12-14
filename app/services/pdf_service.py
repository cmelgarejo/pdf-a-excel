from pathlib import Path
from typing import Iterable, Optional

import pdfplumber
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


def _obtener_campo(mapeo, nombre: str):
    if isinstance(mapeo, dict):
        return mapeo.get(nombre)
    return getattr(mapeo, nombre, None)


def _indice_columna(valor):
    """Convierte una letra Excel o un índice 1-based a índice 0-based."""
    if isinstance(valor, bool) or valor is None:
        return None
    texto = str(valor).strip()
    if texto.isdigit():
        numero = int(texto)
        return numero - 1 if numero > 0 else None
    texto = texto.upper()
    if not texto or not texto.isalpha():
        return None
    numero = 0
    for caracter in texto:
        numero = numero * 26 + ord(caracter) - ord("A") + 1
    return numero - 1


def _esta_activo(mapeo):
    activo = _obtener_campo(mapeo, "activo")
    if activo is None:
        return True
    if isinstance(activo, str):
        return activo.strip().lower() not in {"false", "0", "no", "inactivo", ""}
    return activo is not False and activo != 0


def _aplicar_mapeos(filas, mapeos: Iterable, numero_grilla: int) -> list:
    """Copia a cada columna de salida los valores de su columna de entrada."""
    filas = [list(fila or []) for fila in (filas or [])]
    if not filas:
        return []

    reglas = []
    for regla in mapeos or []:
        if not _esta_activo(regla):
            continue
        numero = _obtener_campo(regla, "numero_grilla")
        indice_grilla = _obtener_campo(regla, "indice_grilla_pdf")
        coincide_numero = numero is not None and numero == numero_grilla
        coincide_indice = indice_grilla is not None and indice_grilla in (
            numero_grilla, numero_grilla - 1
        )
        if numero is not None or indice_grilla is not None:
            if not (coincide_numero or coincide_indice):
                continue
        entrada = _obtener_campo(regla, "columna_entrada")
        salida = _obtener_campo(regla, "columna_salida")
        if entrada is None or salida is None or not str(salida).strip():
            continue
        reglas.append((str(entrada).strip(), str(salida).strip()))

    encabezados = [str(valor).strip() if valor is not None else "" for valor in filas[0]]
    columnas_entrada = []
    for entrada, salida in reglas:
        if entrada in encabezados:
            indice = encabezados.index(entrada)
        else:
            indice = _indice_columna(entrada)
        if indice is not None:
            columnas_entrada.append((indice, salida))

    encabezado_salida = {}
    for indice, salida in columnas_entrada:
        encabezado_salida[salida] = encabezados[indice] if indice < len(encabezados) else ""

    resultado = [encabezado_salida]
    for fila in filas[1:]:
        fila_salida = {}
        for indice, salida in columnas_entrada:
            fila_salida[salida] = fila[indice] if indice < len(fila) else None
        resultado.append(fila_salida)
    return resultado


class PDFService:
    """Extracción de tablas de PDF y generación de archivos Excel."""

    @staticmethod
    def convertir_a_xlsx(
        ruta_pdf: Path,
        ruta_xlsx: Path,
        indice_grilla: Optional[int] = None,
        mapeos: Optional[Iterable] = None,
    ) -> Path:
        grillas = []
        with pdfplumber.open(str(ruta_pdf)) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables() or []:
                    if tabla:
                        grillas.append(tabla)

        if indice_grilla is not None:
            if indice_grilla < 0 or indice_grilla >= len(grillas):
                raise ValueError("El índice de grilla solicitado no existe")
            grillas = [grillas[indice_grilla]]

        grillas = aplicar_mapeos_a_grillas(grillas, mapeos or [])
        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        for filas in grillas:
            for fila in filas:
                if isinstance(fila, dict):
                    hoja.append([_sanitizar_texto_excel(valor) for valor in fila.values()])
                else:
                    hoja.append([_sanitizar_texto_excel(valor) for valor in fila])
            if filas:
                hoja.append([])
        ruta_xlsx = Path(ruta_xlsx)
        ruta_xlsx.parent.mkdir(parents=True, exist_ok=True)
        libro.save(ruta_xlsx)
        return ruta_xlsx
