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
