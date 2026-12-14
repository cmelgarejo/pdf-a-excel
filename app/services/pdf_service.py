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
        """Extrae una grilla del PDF; el índice es 1-based.

        Las tablas se ordenan por página y posición (de arriba hacia abajo y
        de izquierda a derecha). Se excluyen tablas grandes —como mapas y
        reportes— y se mantiene el caso compatible de PDFs con una sola tabla.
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

        tablas = []
        candidatas = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for numero_pagina, pagina in enumerate(pdf.pages):
                ancho_pagina = pagina.width or 1
                alto_pagina = pagina.height or 1
                for tabla_detectada in pagina.find_tables() or []:
                    filas = tabla_detectada.extract()
                    if not filas:
                        continue
                    x0, y0, x1, y1 = tabla_detectada.bbox
                    elemento = (numero_pagina, y0, x0, filas)
                    tablas.append(elemento)

                    ancho_tabla = max(0, x1 - x0)
                    alto_tabla = max(0, y1 - y0)
                    proporcion_area = (ancho_tabla * alto_tabla) / (
                        ancho_pagina * alto_pagina
                    )
                    if (
                        ancho_tabla <= ancho_pagina * 0.65
                        and alto_tabla <= alto_pagina * 0.45
                        and proporcion_area <= 0.20
                    ):
                        candidatas.append(elemento)

        clave_posicion = lambda item: (item[0], item[1], item[2])
        tablas.sort(key=clave_posicion)
        candidatas.sort(key=clave_posicion)

        if candidatas:
            grillas = candidatas
        elif len(tablas) == 1:
            # Compatibilidad para un PDF con una única tabla, aunque no pase
            # los criterios de tamaño de selección.
            grillas = tablas
        else:
            grillas = []

        if indice_grilla_pdf is None:
            seleccionada = grillas[0][3] if grillas else None
        elif indice_grilla_pdf <= len(grillas):
            seleccionada = grillas[indice_grilla_pdf - 1][3]
        elif len(grillas) == 1:
            # Un índice mayor sigue siendo válido cuando sólo existe una grilla.
            seleccionada = grillas[0][3]
        else:
            raise ValueError(
                f"No existe la grilla {indice_grilla_pdf}; "
                f"se detectaron {len(grillas)} grillas seleccionables"
            )

        if not seleccionada:
            raise ValueError("No se detectaron grillas seleccionables en el PDF")

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        for fila in seleccionada:
            hoja.append([
                _sanitizar_texto_excel(valor) if isinstance(valor, str) else valor
                for valor in fila
            ])

        ruta_xlsx.parent.mkdir(parents=True, exist_ok=True)
        libro.save(ruta_xlsx)
        return ruta_xlsx
