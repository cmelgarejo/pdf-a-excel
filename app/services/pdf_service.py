from pathlib import Path
import base64
import json
import urllib.request

import pdfplumber
from fastapi import HTTPException
from openpyxl import Workbook

from app.models.mapeocolumna import aplicar_mapeos_a_grillas as resolver_columnas_mapeadas


def _sanitizar_texto_excel(valor):
    """Elimina caracteres de control que Excel no admite en celdas."""
    if not isinstance(valor, str):
        return valor
    return "".join(
        caracter for caracter in valor
        if caracter in "\t\n\r" or ord(caracter) >= 32
    )


class PDFService:
    """Extrae grillas de PDF, genera XLSX y crea PDFs de ejemplo para demos."""

    def extraer_grillas(self, ruta_pdf):
        """Extrae grillas y limpia caracteres de control de las celdas."""
        grillas = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for pagina in pdf.pages:
                grillas_pagina = set()
                tablas = pagina.extract_tables() or []
                # Los PDFs con bordes ausentes o irregulares pueden no producir
                # tablas con la estrategia predeterminada. Intentar también
                # agrupar el texto por alineación para no perder esas grillas.
                tablas_texto = pagina.extract_tables(table_settings={
                    "vertical_strategy": "text",
                    "horizontal_strategy": "text",
                    "text_x_tolerance": 3,
                    "text_y_tolerance": 3,
                }) or []
                for grilla in tablas + tablas_texto:
                    limpia = [
                        [
                            "" if celda is None else "".join(
                                caracter for caracter in str(celda)
                                if caracter in "\t\n\r" or ord(caracter) >= 32
                            )
                            for celda in fila
                        ]
                        for fila in grilla
                    ]
                    contenido = tuple(tuple(fila) for fila in limpia)
                    # Deduplicar las estrategias de extracción dentro de la
                    # página actual, pero conservar tablas iguales en páginas
                    # distintas: pueden ser grillas diferentes del documento.
                    if contenido and contenido not in grillas_pagina:
                        grillas_pagina.add(contenido)
                        grillas.append(limpia)
        return grillas

    def consultar_grillas(self, ruta_pdf):
        """Devuelve el índice y la fila más probable de encabezados de cada grilla."""
        grillas = self.extraer_grillas(ruta_pdf)
        resultado = []
        for indice, grilla in enumerate(grillas, start=1):
            if not grilla:
                columnas = []
            else:
                # En algunos PDFs pdfplumber genera primero una fila vacía o
                # incompleta por los bordes de la tabla. Revisamos las primeras
                # filas para encontrar la que realmente contiene los títulos.
                filas_candidatas = grilla[:min(5, len(grilla))]

                def puntuar(fila):
                    valores = [" ".join(str(celda or "").split()) for celda in fila]
                    ocupadas = [valor for valor in valores if valor]
                    if not ocupadas:
                        return (0, 0, 0, 0)

                    # Los encabezados suelen contener texto en varias columnas,
                    # mientras que las filas de datos incluyen números, fechas
                    # o valores repetidos. Priorizar texto no numérico evita que
                    # una fila de datos más completa desplace a los títulos.
                    textuales = sum(
                        any(caracter.isalpha() for caracter in valor)
                        for valor in ocupadas
                    )
                    mayormente_textuales = sum(
                        any(caracter.isalpha() for caracter in valor)
                        and not any(caracter.isdigit() for caracter in valor)
                        for valor in ocupadas
                    )
                    # Favorecer etiquetas compactas y descriptivas frente a
                    # filas de datos que contienen números, importes o fechas.
                    palabras = sum(
                        any(caracter.isalpha() for caracter in valor)
                        and not valor.replace(" ", "").replace("-", "").replace("/", "").replace(".", "").isdigit()
                        for valor in ocupadas
                    )
                    proporcion_textual = textuales / len(ocupadas)
                    # Los encabezados suelen ser etiquetas breves; evitar que
                    # una fila de datos con descripciones largas gane solo por
                    # contener más texto.
                    longitud_media = sum(len(valor) for valor in ocupadas) / len(ocupadas)
                    brevedad = -longitud_media
                    # Comparar proporciones antes del conteo absoluto: una fila
                    # de datos extensa puede tener más celdas con texto que el
                    # encabezado, aunque mezcle descripciones y valores. Los
                    # títulos suelen ser breves y mayormente textuales.
                    proporcion_mayormente_textual = mayormente_textuales / len(ocupadas)
                    return (
                        proporcion_mayormente_textual,
                        proporcion_textual,
                        brevedad,
                        palabras,
                        textuales,
                        len(ocupadas),
                    )

                fila_encabezado = max(filas_candidatas, key=puntuar)
                columnas = [" ".join(str(columna or "").split()) for columna in fila_encabezado]

                # Algunos PDFs separan un mismo encabezado en varias filas
                # (por ejemplo, el nombre y su unidad). Completar los títulos
                # vacíos con texto de las filas cercanas antes de usar la
                # extracción alternativa basada en texto.
                if any(not valor for valor in columnas):
                    posicion_encabezado = filas_candidatas.index(fila_encabezado)
                    for desplazamiento in (1, -1, 2, -2):
                        posicion = posicion_encabezado + desplazamiento
                        if not 0 <= posicion < len(filas_candidatas):
                            continue
                        fila_cercana = filas_candidatas[posicion]
                        for indice_columna, valor in enumerate(columnas):
                            if not valor and indice_columna < len(fila_cercana):
                                columnas[indice_columna] = " ".join(
                                    str(fila_cercana[indice_columna] or "").split()
                                )

                # Si quedan títulos vacíos, buscar texto en la misma columna
                # de las primeras filas: en PDFs con celdas combinadas o bordes
                # irregulares, el título puede quedar separado de la fila
                # elegida como encabezado.
                if any(not valor for valor in columnas):
                    for indice_columna, valor in enumerate(columnas):
                        if valor:
                            continue
                        opciones = []
                        for fila in filas_candidatas:
                            if indice_columna >= len(fila):
                                continue
                            texto = " ".join(str(fila[indice_columna] or "").split())
                            if texto and any(caracter.isalpha() for caracter in texto):
                                opciones.append(texto)
                        if opciones:
                            columnas[indice_columna] = max(
                                opciones,
                                key=lambda texto: (not any(c.isdigit() for c in texto), len(texto)),
                            )

                # Si falta algún título, probar también la extracción basada
                # en texto: los bordes y celdas combinadas suelen dejar vacíos
                # los encabezados en la extracción de tabla convencional.
                if not columnas or any(not valor for valor in columnas):
                    try:
                        cantidad_columnas = len(columnas)
                        mejor_candidata = []
                        mejor_puntaje = (0, 0, 0, 0)
                        with pdfplumber.open(ruta_pdf) as pdf:
                            for pagina in pdf.pages:
                                tablas_alineadas = pagina.extract_tables(table_settings={
                                    "vertical_strategy": "text",
                                    "horizontal_strategy": "text",
                                    # La estrategia de texto necesita tolerancias
                                    # explícitas para unir caracteres y líneas
                                    # que el PDF posiciona con pequeñas diferencias.
                                    "text_x_tolerance": 3,
                                    "text_y_tolerance": 3,
                                }) or []
                                for tabla in tablas_alineadas:
                                    if not tabla or (cantidad_columnas and max(
                                        (len(fila) for fila in tabla), default=0
                                    ) < cantidad_columnas):
                                        continue
                                    # La fila de títulos puede aparecer después
                                    # de filas vacías generadas por el trazado.
                                    candidata = max(tabla[:min(10, len(tabla))], key=puntuar)
                                    puntaje = puntuar(candidata)
                                    if puntaje > mejor_puntaje:
                                        mejor_candidata = candidata
                                        mejor_puntaje = puntaje
                        if mejor_candidata:
                            alineadas = [
                                " ".join(str(celda or "").split())
                                for celda in mejor_candidata
                            ]
                            cantidad_columnas = max(len(columnas), len(alineadas))
                            columnas = [
                                (columnas[pos] if pos < len(columnas) else "")
                                or (alineadas[pos] if pos < len(alineadas) else "")
                                for pos in range(cantidad_columnas)
                            ]
                    except (IndexError, ValueError):
                        pass

            # Exponer los títulos con un nombre explícito además de mantener
            # `columnas` por compatibilidad con consumidores existentes.
            # Incluir una muestra de filas para que el cliente pueda mostrar
            # una vista previa de la grilla y permitir elegir sus columnas.
            filas_vista_previa = [
                [" ".join(str(celda or "").split()) for celda in fila]
                for fila in grilla[:10]
            ]
            resultado.append({
                "indice": indice,
                "columnas": columnas,
                "encabezados": columnas,
                "filas": filas_vista_previa,
            })
        return resultado

    def generar_instrucciones_visuales(self, ruta_pdf, api_key):
        """Solicita al modelo instrucciones JSON de ubicación para las grillas."""
        instrucciones = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for indice_pagina, pagina in enumerate(pdf.pages, start=1):
                imagen = pagina.to_image(resolution=100).original
                buffer = __import__('io').BytesIO()
                imagen.save(buffer, format="PNG")
                contenido = base64.b64encode(buffer.getvalue()).decode("ascii")
                payload = {
                    "model": "gpt-4o-mini",
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                    "messages": [{"role": "user", "content": [
                        {"type": "text", "text": "Analiza visualmente esta página PDF como lo haría una persona. Devuelve JSON con la forma {\\\"grillas\\\":[{\\\"bbox\\\":[x0,top,x1,bottom],\\\"columnas\\\":[\\\"encabezado\\\"],\\\"filas\\\":[[\\\"celda\\\"]]}]}. bbox debe usar coordenadas de la página PDF, desde la esquina superior izquierda. Detecta cada tabla completa, identifica visualmente sus columnas y devuelve todas sus filas en el orden correcto, manteniendo cada valor en su columna. Incluye la fila de encabezados en filas. No inventes ni omitas datos; representa las celdas vacías como cadenas vacías."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{contenido}", "detail": "high"}},
                    ]}],
                }
                solicitud = urllib.request.Request(
                    "https://api.openai.com/v1/chat/completions",
                    data=json.dumps(payload).encode(),
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(solicitud, timeout=60) as respuesta:
                    datos = json.loads(respuesta.read())
                salida = json.loads(datos["choices"][0]["message"]["content"])
                if not isinstance(salida, dict) or not isinstance(salida.get("grillas"), list):
                    raise ValueError("OpenAI devolvió una respuesta visual sin una lista de grillas válida")
                for grilla in salida["grillas"]:
                    if not isinstance(grilla, dict):
                        raise ValueError("OpenAI devolvió una grilla visual inválida")
                    bbox = grilla.get("bbox")
                    if (
                        not isinstance(bbox, list)
                        or len(bbox) != 4
                        or any(not isinstance(valor, (int, float)) or isinstance(valor, bool) for valor in bbox)
                    ):
                        raise ValueError("OpenAI devolvió coordenadas inválidas para una grilla visual")
                    columnas = grilla.get("columnas")
                    filas = grilla.get("filas")
                    if (
                        not isinstance(columnas, list)
                        or not isinstance(filas, list)
                        or any(not isinstance(fila, list) for fila in filas)
                    ):
                        raise ValueError("OpenAI devolvió columnas o filas inválidas para una grilla visual")
                    columnas = [" ".join(str(valor or "").split()) for valor in columnas]
                    filas = [
                        [" ".join(str(celda or "").split()) for celda in fila]
                        for fila in filas
                    ]
                    ancho = max([len(columnas)] + [len(fila) for fila in filas])
                    if ancho == 0 or not filas:
                        raise ValueError("OpenAI devolvió una grilla visual vacía")
                    columnas.extend([""] * (ancho - len(columnas)))
                    filas = [fila + [""] * (ancho - len(fila)) for fila in filas]
                    instrucciones.append({
                        "pagina": indice_pagina,
                        "bbox": bbox,
                        "columnas": columnas,
                        "filas": filas,
                    })
        return instrucciones

    def aplicar_instrucciones_visuales(self, ruta_pdf, instrucciones, grillas_existentes):
        """Recorta las regiones sugeridas por el modelo y usa pdfplumber para extraerlas."""
        resultado = []
        with pdfplumber.open(ruta_pdf) as pdf:
            for instruccion in instrucciones:
                indice = instruccion["pagina"] - 1
                if not 0 <= indice < len(pdf.pages):
                    continue
                pagina = pdf.pages[indice]
                x0, top, x1, bottom = [float(valor) for valor in instruccion["bbox"]]
                if x0 < 0 or top < 0 or x1 > pagina.width or bottom > pagina.height or x1 <= x0 or bottom <= top:
                    continue
                filas_visuales = instruccion.get("filas")
                columnas_visuales = instruccion.get("columnas")
                if (
                    not isinstance(filas_visuales, list)
                    or not filas_visuales
                    or any(not isinstance(fila, list) for fila in filas_visuales)
                    or not isinstance(columnas_visuales, list)
                ):
                    raise ValueError("OpenAI devolvió filas o columnas visuales inválidas")
                filas = [
                    ["" if celda is None else " ".join(str(celda).split()) for celda in fila]
                    for fila in filas_visuales
                ]
                columnas = [" ".join(str(columna or "").split()) for columna in columnas_visuales]
                ancho = max([len(columnas)] + [len(fila) for fila in filas])
                if ancho == 0:
                    raise ValueError("OpenAI devolvió una grilla visual sin columnas")
                columnas.extend([""] * (ancho - len(columnas)))
                filas = [fila + [""] * (ancho - len(fila)) for fila in filas]
                resultado.append({"indice": len(resultado) + 1, "columnas": columnas, "encabezados": columnas, "filas": filas, "bbox": instruccion["bbox"]})
        return resultado

    def combinar_grillas(self, grillas_visuales, grillas_convencionales):
        """Completa la detección visual con grillas convencionales que haya omitido."""
        resultado = list(grillas_visuales or [])

        def contenido_normalizado(grilla):
            return tuple(
                tuple(" ".join(str(celda or "").split()) for celda in fila)
                for fila in grilla.get("filas", [])
                if any(str(celda or "").strip() for celda in fila)
            )

        def mismos_limites(a, b):
            bbox_a = a.get("bbox")
            bbox_b = b.get("bbox")
            return (
                isinstance(bbox_a, (list, tuple))
                and isinstance(bbox_b, (list, tuple))
                and len(bbox_a) == len(bbox_b) == 4
                and all(abs(float(x) - float(y)) < 1 for x, y in zip(bbox_a, bbox_b))
            )

        for grilla in grillas_convencionales or []:
            contenido = contenido_normalizado(grilla)
            if not contenido:
                continue
            # No deduplicar por contenido: dos grillas diferentes pueden
            # contener las mismas filas. Solo se consideran duplicadas cuando
            # la detección visual proporciona los mismos límites.
            duplicada = any(
                mismos_limites(grilla_existente, grilla)
                for grilla_existente in resultado
            )
            if not duplicada:
                resultado.append(grilla)
        return resultado

    def detectar_grillas(self, ruta_pdf, api_key=None):
        """Combina detecciones visuales y convencionales para el flujo de procesamiento."""
        grillas_convencionales = self.consultar_grillas(ruta_pdf)
        if not api_key:
            return grillas_convencionales
        try:
            instrucciones = self.generar_instrucciones_visuales(ruta_pdf, api_key)
            grillas_visuales = self.aplicar_instrucciones_visuales(
                ruta_pdf, instrucciones, grillas_convencionales
            ) if instrucciones else []
            return self.combinar_grillas(grillas_visuales, grillas_convencionales)
        except Exception:
            # Una falla o respuesta vacía del modelo no debe descartar la
            # extracción convencional de tablas del PDF.
            return grillas_convencionales

    def generar_pdf_demo_grillas(self, ruta_salida):
        """Genera un PDF de ejemplo con grillas para probar el mapeo de columnas."""
        ruta_salida = Path(ruta_salida)
        grillas = [
            {
                "titulo": "Ventas",
                "columnas": ["Fecha", "Producto", "Cantidad", "Importe"],
                "filas": [
                    ["2026-01-15", "Cuaderno", "12", "3600.00"],
                    ["2026-01-16", "Lapicera", "25", "5000.00"],
                    ["2026-01-17", "Carpeta", "8", "6400.00"],
                    ["2026-01-18", "Regla", "15", "2250.00"],
                ],
            },
            {
                "titulo": "Clientes",
                "columnas": ["Codigo", "Nombre", "Provincia", "Activo"],
                "filas": [
                    ["C-101", "Ana Perez", "Buenos Aires", "Si"],
                    ["C-102", "Luis Gomez", "Cordoba", "Si"],
                    ["C-103", "Marta Diaz", "Santa Fe", "No"],
                    ["C-104", "Juan Ruiz", "Mendoza", "Si"],
                ],
            },
        ]
        comandos = ["BT /F1 18 Tf 50 790 Td (Demo de mapeo de grillas - ejemplo descargable) Tj ET"]
        for indice, grilla in enumerate(grillas):
            top = 735 - indice * 310
            comandos.append(f"BT /F1 13 Tf 50 {top} Td ({grilla['titulo']}) Tj ET")
            filas = [grilla["columnas"]] + grilla["filas"]
            anchos = [100, 170, 100, 100]
            alto_fila = 30
            x0, y0 = 50, top - 20
            ancho_total = sum(anchos)
            alto_total = alto_fila * len(filas)
            comandos.append(f"{x0} {y0} m {x0 + ancho_total} {y0} l {x0 + ancho_total} {y0 - alto_total} l {x0} {y0 - alto_total} l h S")
            for fila_indice in range(1, len(filas)):
                y = y0 - fila_indice * alto_fila
                comandos.append(f"{x0} {y} m {x0 + ancho_total} {y} l S")
            x = x0
            for ancho in anchos[:-1]:
                x += ancho
                comandos.append(f"{x} {y0} m {x} {y0 - alto_total} l S")
            for fila_indice, fila in enumerate(filas):
                x = x0
                y = y0 - fila_indice * alto_fila - 19
                for celda, ancho in zip(fila, anchos):
                    texto = str(celda).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                    comandos.append(f"BT /F1 10 Tf {x + 5} {y} Td ({texto}) Tj ET")
                    x += ancho
        contenido = "\n".join(comandos).encode("ascii")
        objetos = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(contenido)).encode("ascii") + b" >>\nstream\n" + contenido + b"\nendstream",
        ]
        pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for numero, objeto in enumerate(objetos, start=1):
            offsets.append(len(pdf))
            pdf.extend(f"{numero} 0 obj\n".encode("ascii") + objeto + b"\nendobj\n")
        posicion_xref = len(pdf)
        pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{posicion_xref}\n%%EOF\n".encode("ascii"))
        ruta_salida.parent.mkdir(parents=True, exist_ok=True)
        ruta_salida.write_bytes(pdf)
        return ruta_salida

    def procesar_pdf(self, ruta_pdf, mapeos, ruta_salida=None, api_key=None, grillas_visuales=None):
        """Procesa un PDF con análisis visual de OpenAI y genera un XLSX."""
        ruta_pdf = Path(ruta_pdf)
        destino = Path(ruta_salida) if ruta_salida else ruta_pdf.with_suffix(".xlsx")
        try:
            if grillas_visuales is None:
                detectadas = self.detectar_grillas(ruta_pdf, api_key)
            else:
                detectadas = self.combinar_grillas(
                    grillas_visuales, self.consultar_grillas(ruta_pdf)
                )
            if not detectadas:
                raise ValueError("No se detectaron grillas en el PDF")
            grillas = [grilla.get("filas", []) for grilla in detectadas]
        except HTTPException:
            raise
        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail=f"Falló el análisis visual del PDF con OpenAI: {error}",
            ) from error
        try:
            resultados = resolver_columnas_mapeadas(grillas, mapeos)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Datos"
        fila_excel = 1
        for resultado in resultados:
            for fila in resultado:
                for columna_excel, valor in enumerate(fila, start=1):
                    hoja.cell(
                        row=fila_excel,
                        column=columna_excel,
                        value=_sanitizar_texto_excel(valor),
                    )
                fila_excel += 1
        libro.save(destino)
        return destino

    def procesar(self, ruta_pdf, mapeos, ruta_salida=None):
        """Alias para consumidores que utilizan el nombre corto del método."""
        return self.procesar_pdf(ruta_pdf, mapeos, ruta_salida)
