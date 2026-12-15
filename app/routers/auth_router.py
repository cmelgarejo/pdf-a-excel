from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.auth_usuario import AuthUsuario
from app.schemas.auth_usuario import (
    Credenciales, RespuestaLogin, UsuarioResponse, NuevoUsuario,
)
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencias import usuario_actual, exigir_admin

router = APIRouter(prefix="/auth", tags=["Autenticación"])


class PIKeyRequest(BaseModel):
    pi_key: str


@router.get("/pi-key")
def obtener_pi_key(usuario: AuthUsuario = Depends(usuario_actual)):
    """Devuelve la PI key persistida para el usuario autenticado."""
    return {"pi_key": usuario.pi_key or "", "configurado": bool(usuario.pi_key)}


@router.put("/pi-key")
def guardar_pi_key(
    datos: PIKeyRequest,
    db: Session = Depends(get_db),
    usuario: AuthUsuario = Depends(usuario_actual),
):
    """Guarda la PI key en la cuenta del usuario autenticado."""
    clave = datos.pi_key.strip()
    if not clave:
        raise HTTPException(status_code=400, detail="La PI key no puede estar vacía")
    usuario.pi_key = clave
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return {"configurado": True}


@router.post("/login", response_model=RespuestaLogin)
def login(datos: Credenciales, db: Session = Depends(get_db)):
    """
    Entrega un token a cambio de credenciales válidas.

    El mensaje de error es el mismo para "ese email no existe" y "la
    contraseña está mal". Si fueran distintos, cualquiera podría usar el login
    para averiguar qué emails están registrados.
    """
    usuario = db.query(AuthUsuario).filter(
        AuthUsuario.email == datos.email,
        AuthUsuario.activo == True,
    ).first()

    if not usuario or not verify_password(datos.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")

    token = create_access_token({"sub": str(usuario.id)})
    return {"token": token, "usuario": usuario}


@router.get("/yo", response_model=UsuarioResponse)
def quien_soy(usuario: AuthUsuario = Depends(usuario_actual)):
    """Devuelve quién es el dueño del token. El frontend lo usa al cargar."""
    return usuario


@router.get("/usuarios", response_model=List[UsuarioResponse])
def listar_usuarios(
    db: Session = Depends(get_db),
    _admin: AuthUsuario = Depends(exigir_admin),
):
    return db.query(AuthUsuario).all()


@router.post("/usuarios", response_model=UsuarioResponse, status_code=201)
def crear_usuario(
    datos: NuevoUsuario,
    db: Session = Depends(get_db),
    _admin: AuthUsuario = Depends(exigir_admin),
):
    if db.query(AuthUsuario).filter(AuthUsuario.email == datos.email).first():
        raise HTTPException(status_code=400, detail="Ese email ya está registrado")

    if len(datos.password) < 8:
        raise HTTPException(status_code=400, detail="La contraseña necesita al menos 8 caracteres")

    if datos.rol not in ("admin", "usuario"):
        raise HTTPException(status_code=400, detail="El rol tiene que ser 'admin' o 'usuario'")

    usuario = AuthUsuario(
        email=datos.email,
        nombre=datos.nombre,
        password_hash=hash_password(datos.password),
        rol=datos.rol,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario