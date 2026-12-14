"""Conversión PDF → XLSX para /documentos/{id}/procesar."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pdfplumber
from openpyxl import Workbook


class PDFService:
    @staticmethod
    def convertir_a_xlsx(ruta_pdf: Path) -> BytesIO:
        if not ruta_pdf.is_file():
            raise FileNotFoundError(f"PDF no encontrado: {ruta_pdf}")
        buf = BytesIO()
        wb = Workbook()
        ws = wb.active
        ws.title = "Datos"
        row = 1
        with pdfplumber.open(ruta_pdf) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables() or []:
                    for table_row in table:
                        for col, cell in enumerate(table_row or [], 1):
                            ws.cell(row=row, column=col, value=cell)
                        row += 1
        wb.save(buf)
        buf.seek(0)
        return buf
