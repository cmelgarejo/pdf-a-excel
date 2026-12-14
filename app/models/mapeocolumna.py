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


def _campo(mapeo, nombre, predeterminado=None):
    if isinstance(mapeo, dict):
        return mapeo.get(nombre, predeterminado)
    return getattr(mapeo, nombre, predeterminado)


def _indice_columna(valor):
    """Interpreta un índice 1-based o una letra de columna Excel."""
    if isinstance(valor, bool) or valor is None:
        return None
    texto = str(valor).strip()
    if texto.isdigit():
        indice = int(texto) - 1
        return indice if indice >= 0 else None
    texto = texto.upper()
    if not texto or not texto.isalpha():
        return None
    indice = 0
    for caracter in texto:
        indice = indice * 26 + ord(caracter) - ord("A") + 1
    return indice - 1


def _esta_activo(mapeo):
    activo = _campo(mapeo, "activo", True)
    if isinstance(activo, str):
        return activo.strip().lower() not in {"false", "0", "no", "inactivo", ""}
    return activo is not False and activo != 0


def aplicar_mapeos_a_grillas(grillas, mapeos):
    """Copia los valores de las columnas de origen a sus columnas de salida.

    Las filas extraídas suelen ser listas, con la primera fila como encabezado.
    ``columna_entrada`` puede identificar el encabezado, un índice 1-based o
    una letra Excel. Se conservan todas las columnas originales y se añade o
    actualiza la clave indicada por ``columna_salida`` con el dato de origen.
    """
    reglas = [
        mapeo for mapeo in (mapeos or [])
        if _esta_activo(mapeo)
        and _campo(mapeo, "columna_entrada") is not None
        and _campo(mapeo, "columna_salida") is not None
        and str(_campo(mapeo, "columna_salida")).strip()
    ]

    resultado = []
    for numero_grilla, filas in enumerate(grillas or [], start=1):
        filas = list(filas or [])
        reglas_grilla = []
        for mapeo in reglas:
            numero = _campo(mapeo, "numero_grilla")
            indice_grilla = _campo(mapeo, "indice_grilla_pdf")
            coincide_numero = numero is None or numero == numero_grilla
            coincide_indice = (
                indice_grilla is None
                or indice_grilla == numero_grilla
                or indice_grilla == numero_grilla - 1
            )
            if numero is None and indice_grilla is None:
                reglas_grilla.append(mapeo)
            elif ((numero is not None and coincide_numero)
                  or (indice_grilla is not None and coincide_indice)):
                reglas_grilla.append(mapeo)

        if not filas:
            resultado.append([])
            continue

        primera_fila = filas[0]
        if isinstance(primera_fila, dict):
            encabezados = list(primera_fila.keys())
            encabezado_salida = dict(primera_fila)
        else:
            encabezados = list(primera_fila or [])
            encabezado_salida = {
                encabezado: encabezado
                for encabezado in encabezados
                if encabezado is not None
            }

        columnas = []
        for mapeo in reglas_grilla:
            entrada = _campo(mapeo, "columna_entrada")
            salida = str(_campo(mapeo, "columna_salida")).strip()
            if isinstance(entrada, str) and entrada in encabezados:
                indice = encabezados.index(entrada)
                clave_entrada = encabezados[indice]
            else:
                indice = _indice_columna(entrada)
                clave_entrada = encabezados[indice] if (
                    indice is not None and indice < len(encabezados)
                ) else None
            if indice is not None and indice >= 0:
                columnas.append((indice, clave_entrada, salida))
                if clave_entrada is not None:
                    encabezado_salida[salida] = encabezado_salida.get(
                        clave_entrada, clave_entrada
                    )
                else:
                    encabezado_salida[salida] = salida

        filas_mapeadas = [encabezado_salida]
        for fila in filas[1:]:
            if isinstance(fila, dict):
                fila_mapeada = dict(fila)
            else:
                fila = list(fila or [])
                fila_mapeada = {
                    encabezados[indice]: fila[indice]
                    for indice in range(min(len(encabezados), len(fila)))
                    if encabezados[indice] is not None
                }

            for indice, clave_entrada, salida in columnas:
                if isinstance(fila, dict):
                    if clave_entrada is not None and clave_entrada in fila:
                        valor = fila[clave_entrada]
                    elif str(_campo(
                        next((m for m in reglas_grilla
                              if str(_campo(m, "columna_salida")).strip() == salida), {}),
                        "columna_entrada", ""
                    )) in fila:
                        entrada_clave = str(_campo(
                            next((m for m in reglas_grilla
                                  if str(_campo(m, "columna_salida")).strip() == salida), {}),
                            "columna_entrada", ""
                        ))
                        valor = fila[entrada_clave]
                    else:
                        valor = fila.get(clave_entrada) if clave_entrada is not None else None
                else:
                    valor = fila[indice] if indice < len(fila) else None
                fila_mapeada[salida] = valor

            filas_mapeadas.append(fila_mapeada)
        resultado.append(filas_mapeadas)

    return resultado
