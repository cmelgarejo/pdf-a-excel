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
    def convertir_a_xlsx(ruta_pdf: Path, ruta_xlsx: Path) -> Path:
        """Extrae las tablas detectadas en el PDF y las escribe en un XLSX."""
        ruta_pdf = Path(ruta_pdf)
        ruta_xlsx = Path(ruta_xlsx)
        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"

        filas_escritas = 0
        with pdfplumber.open(ruta_pdf) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables() or []:
                    for fila in tabla:
                        hoja.append([
                            _sanitizar_texto_excel(valor)
                            if isinstance(valor, str)
                            else ("" if valor is None else valor)
                            for valor in fila
                        ])
                        filas_escritas += 1
                    # Separa las tablas de distintas páginas/tablas en la hoja.
                    if tabla:
                        hoja.append([])

        if not filas_escritas:
            hoja.append(["No se encontraron tablas en el PDF"])

        libro.save(ruta_xlsx)
        return ruta_xlsx
