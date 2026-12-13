from sqlalchemy.orm import Session
from app.models.mapeocolumna import MapeoColumna
from app.schemas.mapeocolumna import MapeoColumnaCreate, MapeoColumnaUpdate
from app.core.security import hash_password
from typing import List, Optional

class MapeoColumnaRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, filtros: Optional[List[dict]] = None) -> List[MapeoColumna]:
        """
        Lista los registros, opcionalmente filtrados.

        Cada filtro es {"campo": "debe", "op": ">", "valor": 1000}. Los
        operadores permitidos están en una lista cerrada y el campo tiene que
        existir en el modelo: así una consulta armada desde fuera (el asistente
        traduce lenguaje natural a filtros) no puede pedir cualquier cosa.
        Un filtro inválido se ignora en vez de romper la consulta.
        """
        query = self.db.query(MapeoColumna).filter(MapeoColumna.activo == True)

        for f in (filtros or []):
            columna = getattr(MapeoColumna, f.get("campo", ""), None)
            if columna is None:
                continue
            op = f.get("op")
            valor = f.get("valor")
            if op == "=":
                query = query.filter(columna == valor)
            elif op == "!=":
                query = query.filter(columna != valor)
            elif op == ">":
                query = query.filter(columna > valor)
            elif op == "<":
                query = query.filter(columna < valor)
            elif op == ">=":
                query = query.filter(columna >= valor)
            elif op == "<=":
                query = query.filter(columna <= valor)
            elif op == "contiene":
                query = query.filter(columna.ilike(f"%{valor}%"))

        return query.all()

    def get_by_id(self, id: int) -> Optional[MapeoColumna]:
        return self.db.query(MapeoColumna).filter(MapeoColumna.id == id).first()

    def create(self, data: MapeoColumnaCreate) -> MapeoColumna:
        # El password NUNCA se guarda como llegó. security.py ya trae
        # hash_password(); antes existía pero nadie lo llamaba, así que la
        # contraseña terminaba en la base en texto plano.
        valores = data.model_dump()
        if "password" in valores:
            valores["password"] = hash_password(valores["password"])
        entity = MapeoColumna(**valores)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, id: int, data: MapeoColumnaUpdate) -> Optional[MapeoColumna]:
        entity = self.get_by_id(id)
        if not entity:
            return None
        for key, value in data.model_dump(exclude_none=True).items():
            if key == "password":
                value = hash_password(value)
            setattr(entity, key, value)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if not entity:
            return False
        self.db.delete(entity)
        self.db.commit()
        return True

    # ═══════════ TODO: consultas y reportes de MapeoColumna ═══════════
    # Las consultas del negocio van acá, no en el service.
    #   def buscar_por_columna_entrada(self, columna_entrada): ...
    # Usá self.db.query(MapeoColumna) para armarlas.
    # ════════════════════════════════════════════════════════
