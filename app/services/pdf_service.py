from pathlib import Path
import re
import unicodedata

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

    def procesar_pdf(self, ruta_pdf, mapeos=None, ruta_salida=None):
        grillas = self.extraer_grillas(ruta_pdf)
        grillas_salida = aplicar_mapeos_a_grillas(grillas, mapeos or [])
        ruta = Path(ruta_salida) if ruta_salida else Path(ruta_pdf).with_suffix(".xlsx")
        return self._guardar_grillas(grillas_salida, ruta)

    def generar_excel(self, grillas, ruta_salida, mapeos=None):
        """Genera un XLSX desde grillas previamente extraídas."""
        grillas_salida = aplicar_mapeos_a_grillas(grillas, mapeos or [])
        return self._guardar_grillas(grillas_salida, ruta_salida)
