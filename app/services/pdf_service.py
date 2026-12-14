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
        """Extrae tablas; el índice de grilla es 1-based.

        ``numero_grilla`` se acepta como alias para mantener compatibilidad con
        registros/API que utilizan ese nombre de campo.
        """
        if indice_grilla_pdf is not None and numero_grilla is not None:
            if indice_grilla_pdf != numero_grilla:
                raise ValueError("Los índices de grilla PDF indicados no coinciden")
        if indice_grilla_pdf is None:
            indice_grilla_pdf = numero_grilla

        ruta_pdf = Path(ruta_pdf)
        ruta_xlsx = Path(ruta_xlsx)
        if indice_grilla_pdf is not None and indice_grilla_pdf < 1:
            raise ValueError("El índice de grilla PDF debe ser 1 o mayor")

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"

        filas_escritas = 0
        indice_grilla_actual = 0
        with pdfplumber.open(ruta_pdf) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables() or []:
                    indice_grilla_actual += 1
                    if indice_grilla_pdf is not None and indice_grilla_actual != indice_grilla_pdf:
                        continue
                    for fila in tabla:
                        hoja.append([
                            _sanitizar_texto_excel(valor)
                            if isinstance(valor, str)
                            else ("" if valor is None else valor)
                            for valor in fila
                        ])
                        filas_escritas += 1
                    if tabla:
                        hoja.append([])
                    if indice_grilla_pdf is not None:
                        break
                if indice_grilla_pdf is not None and filas_escritas:
                    break

        if not filas_escritas:
            if indice_grilla_pdf is not None:
                raise ValueError(f"No se encontró la grilla PDF número {indice_grilla_pdf}")
            hoja.append(["No se encontraron tablas en el PDF"])

        libro.save(ruta_xlsx)
        return ruta_xlsx
