from sqlalchemy import create_engine, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _sql_tipo_columna(col) -> str:
    t = type(col.type).__name__
    if t in ("Integer", "BigInteger", "SmallInteger"):
        return "INTEGER"
    if t in ("Boolean",):
        return "BOOLEAN"
    if t in ("DateTime",):
        return "TIMESTAMP WITH TIME ZONE"
    if t in ("Date",):
        return "DATE"
    if t in ("Time",):
        return "TIME"
    if t in ("Float", "Numeric"):
        return "DOUBLE PRECISION"
    return "VARCHAR"


def asegurar_columnas_faltantes() -> None:
    """create_all no agrega columnas a tablas existentes — sync al arrancar."""
    insp = inspect(engine)
    with engine.begin() as conn:
        for table in Base.metadata.tables.values():
            if not insp.has_table(table.name):
                continue
            existentes = {c["name"] for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name in existentes:
                    continue
                sql_tipo = _sql_tipo_columna(col)
                null_sql = "" if col.nullable else " NOT NULL"
                conn.execute(text(
                    f'ALTER TABLE "{table.name}" '
                    f'ADD COLUMN IF NOT EXISTS "{col.name}" {sql_tipo}{null_sql}'
                ))