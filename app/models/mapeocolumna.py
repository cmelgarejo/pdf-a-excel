import re
import unicodedata

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.sql import func

from app.database import Base


class MapeoColumna(Base):
    __tablename__ = "mapeocolumnas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    columna_entrada = Column(String)
    columna_salida = Column(String)
    # Ambos campos representan la grilla seleccionada; se conservan para compatibilidad.
    indice_grilla_pdf = Column(Integer)
    numero_grilla = Column(Integer)
    activo = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())


def _campo(mapeo, nombre, predeterminado=None):
    if isinstance(mapeo, dict):
        return mapeo.get(nombre, predeterminado)
    return getattr(mapeo, nombre, predeterminado)


def _normalizar(valor):
    texto = unicodedata.normalize("NFKD", str(valor or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", texto.casefold()))


def _indice_columna(valor):
    """Devuelve índice cero-based para un número 1-based o referencia Excel."""
    if isinstance(valor, bool) or valor is None:
        return None
    texto = str(valor).strip()
    if texto.isdigit():
        numero = int(texto)
        return numero - 1 if numero > 0 else None
    if not re.fullmatch(r"[A-Za-z]{1,3}", texto):
        return None
    numero = 0
    for caracter in texto.upper():
        numero = numero * 26 + ord(caracter) - ord("A") + 1
    return numero - 1


def _esta_activo(mapeo):
    activo = _campo(mapeo, "activo", True)
    if isinstance(activo, str):
        return activo.strip().casefold() not in {"false", "0", "no", "inactivo", ""}
    return activo is not False and activo != 0


def _indice_grilla(mapeo):
    """Devuelve el índice cero-based de grilla, aceptando campos 1-based."""
    indice = _campo(mapeo, "indice_grilla_pdf")
    numero = _campo(mapeo, "numero_grilla")
    try:
        if indice is not None:
            return int(indice) - 1
        if numero is not None:
            return int(numero) - 1
    except (TypeError, ValueError):
        return None
    return None


def _fila_texto(fila):
    return ["" if celda is None else str(celda).strip() for celda in (fila or [])]


def _encabezado_para(filas, reglas):
    """Detecta encabezados al inicio de la grilla, incluso si están partidos en filas."""
    objetivos = [_normalizar(_campo(regla, "columna_entrada")) for regla in reglas]
    objetivos = [objetivo for objetivo in objetivos if objetivo]
    if not filas:
        return 0, []

    mejor = None
    limite = min(len(filas), 40)
    for inicio in range(limite):
        partes = []
        for fin in range(inicio, min(limite, inicio + 4)):
            partes.append(_fila_texto(filas[fin]))
            ancho = max((len(parte) for parte in partes), default=0)
            encabezados = []
            for columna in range(ancho):
                valores = []
                for parte in partes:
                    valor = parte[columna] if columna < len(parte) else ""
                    if valor and valor not in valores:
                        valores.append(valor)
                encabezados.append(" ".join(valores).strip())
            normalizados = [_normalizar(valor) for valor in encabezados]
            coincidencias = sum(
                any(encabezado == objetivo or objetivo in encabezado for encabezado in normalizados)
                for objetivo in objetivos
            )
            candidato = (coincidencias, -inicio, -(fin - inicio), fin + 1, encabezados)
            if mejor is None or candidato[:3] > mejor[:3]:
                mejor = candidato

    if mejor is None or mejor[0] == 0:
        return 0, _fila_texto(filas[0])
    return mejor[3], mejor[4]


def _resolver_columna(entrada, encabezados):
    """Resuelve una entrada contra encabezados posiblemente unidos entre filas."""
    objetivo = _normalizar(entrada)
    normalizados = [_normalizar(encabezado) for encabezado in encabezados]
    for indice, encabezado in enumerate(normalizados):
        if objetivo and encabezado == objetivo:
            return indice
    for indice, encabezado in enumerate(normalizados):
        if objetivo and objetivo in encabezado:
            return indice
    return None


def _aplicar_mapeos_explicitos(grillas, mapeos):
    """Genera filas de salida sólo a partir de las columnas mapeadas activas."""
    por_grilla = {}
    for mapeo in mapeos or []:
        if not _esta_activo(mapeo):
            continue
        indice = _indice_grilla(mapeo)
        if indice is None:
            continue
        por_grilla.setdefault(indice, []).append(mapeo)

    resultados = []
    for indice, reglas in por_grilla.items():
        if indice < 0 or indice >= len(grillas):
            numero_grilla = indice + 1
            raise ValueError(f"No existe la grilla {numero_grilla} en el PDF")

        filas = grillas[indice] or []
        fin_encabezado, encabezados = _encabezado_para(filas, reglas)
        indices_columnas = []
        for regla in reglas:
            entrada = _campo(regla, "columna_entrada")
            columna = _resolver_columna(entrada, encabezados)
            if columna is None:
                detectados = ", ".join(repr(valor) for valor in encabezados) or "(ninguno)"
                raise ValueError(
                    f"No se resolvió la columna de entrada {entrada!r} en la grilla {indice + 1}. "
                    f"Encabezados detectados: {detectados}"
                )
            indices_columnas.append(columna)

        salidas = [str(_campo(regla, "columna_salida") or "") for regla in reglas]
        resultado = [salidas]
        for fila in filas[fin_encabezado:]:
            texto = _fila_texto(fila)
            if not any(texto):
                continue
            resultado.append([
                fila[columna] if columna < len(fila) else None
                for columna in indices_columnas
            ])
        resultados.append(resultado)
    return resultados


def resolver_columnas_mapeadas(grillas, mapeos):
    """Resuelve y aplica los mapeos activos sobre sus grillas (índices 1-based)."""
    return _aplicar_mapeos_explicitos(grillas, mapeos)


def aplicar_mapeos_a_grillas(grillas, mapeos):
    """Compatibilidad con el nombre histórico usado por el servicio PDF."""
    return resolver_columnas_mapeadas(grillas, mapeos)
