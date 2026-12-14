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
    """Devuelve índice cero-based para un número 1-based o una referencia Excel."""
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
    """indice_grilla_pdf es cero-based; numero_grilla es 1-based."""
    indice = _campo(mapeo, "indice_grilla_pdf")
    numero = _campo(mapeo, "numero_grilla")
    try:
        if indice is not None:
            return int(indice)
        if numero is not None:
            return int(numero) - 1
    except (TypeError, ValueError):
        return None
    return None


def _fila_texto(fila):
    return ["" if celda is None else str(celda).strip() for celda in (fila or [])]


def _encabezado_para(filas, reglas):
    """Busca en el inicio de la grilla un encabezado desplazado o partido en filas."""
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
            # Favorecer coincidencias, luego el encabezado más temprano y el más corto.
            candidato = (coincidencias, -inicio, -(fin - inicio), fin + 1, encabezados)
            if mejor is None or candidato[:3] > mejor[:3]:
                mejor = candidato

    if mejor is None or mejor[0] == 0:
        return 0, _fila_texto(filas[0])
    return mejor[3], mejor[4]


def _resolver_columna(entrada, encabezados):
    """Resuelve por nombre normalizado antes de considerar una referencia posicional."""
    objetivo = _normalizar(entrada)
    normalizados = [_normalizar(encabezado) for encabezado in encabezados]
    if objetivo:
        for indice, encabezado in enumerate(normalizados):
            if encabezado == objetivo:
                return indice
        coincidencias = [
            indice for indice, encabezado in enumerate(normalizados)
            if encabezado and (objetivo in encabezado or encabezado in objetivo)
        ]
        if len(coincidencias) == 1:
            return coincidencias[0]

    indice = _indice_columna(entrada)
    if indice is not None and (not encabezados or indice < len(encabezados)):
        return indice
    return None


def aplicar_mapeos_a_grillas(grillas, mapeos):
    """Aplica cada mapeo solo a su grilla y conserva los valores de sus filas."""
    grillas = grillas or []
    reglas = [mapeo for mapeo in (mapeos or []) if _esta_activo(mapeo)]
    if not reglas:
        return grillas

    por_grilla = {}
    for regla in reglas:
        indice = _indice_grilla(regla)
        if indice is None:
            # Los mapeos legacy sin índice conservan el comportamiento de la primera grilla.
            indice = 0
        if 0 <= indice < len(grillas):
            por_grilla.setdefault(indice, []).append(regla)

    salida = []
    for indice, reglas_grilla in por_grilla.items():
        filas = grillas[indice] or []
        inicio_datos, encabezados = _encabezado_para(filas, reglas_grilla)
        columnas = []
        for regla in reglas_grilla:
            columna = _resolver_columna(_campo(regla, "columna_entrada"), encabezados)
            if columna is not None:
                columnas.append((columna, str(_campo(regla, "columna_salida") or "").strip()))

        if not columnas:
            continue
        tabla = [[nombre for _, nombre in columnas]]
        for fila in filas[inicio_datos:]:
            celdas = _fila_texto(fila)
            if not any(celdas):
                continue
            tabla.append([celdas[columna] if columna < len(celdas) else "" for columna, _ in columnas])
        salida.append(tabla)

    # No sustituir silenciosamente el documento por una salida vacía si ninguna regla
    # pudo vincularse con una grilla/columna.
    return salida if salida else grillas
