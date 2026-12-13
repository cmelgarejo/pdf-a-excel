from pydantic import BaseModel, EmailStr
from datetime import datetime


class Credenciales(BaseModel):
    email: EmailStr
    password: str


class UsuarioResponse(BaseModel):
    """
    Lo que se devuelve sobre un usuario.

    No incluye password_hash. Un hash no es la contraseña, pero regalarlo
    permite atacarlo con calma y sin que nadie se entere.
    """
    id: int
    email: EmailStr
    nombre: str
    rol: str
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True


class RespuestaLogin(BaseModel):
    token: str
    usuario: UsuarioResponse


class NuevoUsuario(BaseModel):
    email: EmailStr
    nombre: str
    password: str
    rol: str = "usuario"