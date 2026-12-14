from pathlib import Path

import pdfplumber
from openpyxl import Workbook


def _sanitizar_texto_excel(valor: str) -> str:
    """Elimina caracteres de control que Excel no admite en celdas."""
    return "".join(
        caracter
        for caracter in valor
        if caracter in "\t\n\r" or ord(caracter) >= 32
    )


class PDFService:
    """Extracción de tablas de PDF y generación de archivos Excel."""

    @staticmethod
    def convertir_a_xlsx(
        ruta_pdf: Path,
        ruta_xlsx: Path,
        indice_grilla_pdf: int = None,
        numero_grilla: int = None,
    ) -> Path:
        """Extrae la grilla indicada por índice 1-based y genera un Excel."""
        if indice_grilla_pdf is not None and numero_grilla is not None:
            if indice_grilla_pdf != numero_grilla:
                raise ValueError("Los índices de grilla PDF indicados no coinciden")
        if indice_grilla_pdf is None:
            indice_grilla_pdf = numero_grilla

        ruta_pdf = Path(ruta_pdf)
        ruta_xlsx = Path(ruta_xlsx)
        if indice_grilla_pdf is not None:
            if isinstance(indice_grilla_pdf, bool) or not isinstance(indice_grilla_pdf, int):
                raise ValueError("El índice de grilla PDF debe ser un entero")
            if indice_grilla_pdf < 1:
                raise ValueError("El índice de grilla PDF debe ser 1 o mayor")

        grillas = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for numero_pagina, pagina in enumerate(pdf.pages):
                for tabla_detectada in pagina.find_tables() or []:
                    filas = tabla_detectada.extract()
                    if filas:
                        x0, y0, _x1, _y1 = tabla_detectada.bbox
                        grillas.append((numero_pagina, y0, x0, filas))

        # El índice se cuenta sobre todas las grillas detectadas, en orden de
        # página y posición (de arriba hacia abajo y de izquierda a derecha).
        grillas.sort(key=lambda grilla: (grilla[0], grilla[1], grilla[2]))
        if not grillas:
            raise ValueError("No se detectaron grillas seleccionables en el PDF")

        indice_seleccion = 1 if indice_grilla_pdf is None else indice_grilla_pdf
        if indice_seleccion > len(grillas):
            raise ValueError(
                f"No existe la grilla {indice_seleccion}; "
                f"se detectaron {len(grillas)} grillas seleccionables"
            )

        # El índice configurado es 1-based; seleccionar sólo las filas de esa grilla.
        grilla_seleccionada = grillas[indice_seleccion - 1][3]

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        for fila in grilla_seleccionada:
            hoja.append([
                _sanitizar_texto_excel(valor) if isinstance(valor, str) else valor
                for valor in fila
            ])

        ruta_xlsx.parent.mkdir(parents=True, exist_ok=True)
        libro.save(ruta_xlsx)
        return ruta_xlsx
