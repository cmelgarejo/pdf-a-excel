from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base


class AuthUsuario(Base):
    """
    Usuario del sistema: quién puede entrar y con qué permisos.

    Tabla propia y separada de las entidades del negocio. Si mañana el dominio
    cambia —se agregan campos a Cliente, se renombra una tabla— el acceso al
    sistema no se ve afectado.
    """
    __tablename__ = "auth_usuarios"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nombre = Column(String, nullable=False)
    # Guarda el hash de bcrypt, nunca la contraseña.
    password_hash = Column(String, nullable=False)
    # "admin" puede administrar usuarios; "usuario" sólo usa el sistema.
    rol = Column(String, nullable=False, default="usuario")
    # Clave del conector OpenAI asociada a la cuenta del usuario.
    pi_key = Column(String, nullable=True)
    activo = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), server_default=func.now())