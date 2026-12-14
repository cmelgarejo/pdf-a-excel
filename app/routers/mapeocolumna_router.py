from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class MapeoColumna(Base):
    __tablename__ = "mapeo_columnas"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    columna_entrada: Mapped[str] = mapped_column(String, nullable=False)
    columna_salida: Mapped[str] = mapped_column(String, nullable=False)
