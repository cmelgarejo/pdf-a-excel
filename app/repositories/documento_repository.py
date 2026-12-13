from sqlalchemy.orm import Session
from app.models.documento import Documento
from app.schemas.documento import DocumentoCreate, DocumentoUpdate
from app.core.security import hash_password
from typing import List, Optional

class DocumentoRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self, filtros: Optional[List[dict]] = None) -> List[Documento]:
        """
        Lista los registros, opcionalmente filtrados.

        Cada filtro es {"campo": "debe", "op": ">", "valor": 1000}. Los
        operadores permitidos están en una lista cerrada y el campo tiene que
        existir en el modelo: así una consulta armada desde fuera (el asistente
        traduce lenguaje natural a filtros) no puede pedir cualquier cosa.
        Un filtro inválido se ignora en vez de romper la consulta.
        """
        query = self.db.query(Documento).filter(Documento.activo == True)

        for f in (filtros or []):
            columna = getattr(Documento, f.get("campo", ""), None)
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

    def get_by_id(self, id: int) -> Optional[Documento]:
        return self.db.query(Documento).filter(Documento.id == id).first()

    def create(self, data: DocumentoCreate) -> Documento:
        # El password NUNCA se guarda como llegó. security.py ya trae
        # hash_password(); antes existía pero nadie lo llamaba, así que la
        # contraseña terminaba en la base en texto plano.
        valores = data.model_dump()
        if "password" in valores:
            valores["password"] = hash_password(valores["password"])
        entity = Documento(**valores)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, id: int, data: DocumentoUpdate) -> Optional[Documento]:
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

    # ═══════════ TODO: consultas y reportes de Documento ═══════════
    # Las consultas del negocio van acá, no en el service.
    #   def buscar_por_nombre_archivo(self, nombre_archivo): ...
    # Usá self.db.query(Documento) para armarlas.
    # ════════════════════════════════════════════════════════
