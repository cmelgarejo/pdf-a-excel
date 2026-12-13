from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from app.database import get_db
from app.core.config import settings
from app.models.auth_usuario import AuthUsuario


def usuario_actual(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
) -> AuthUsuario:
    """
    Corta el pedido si no hay una sesión válida.

    Se usa como dependencia en los routers del negocio:

        router = APIRouter(dependencies=[Depends(usuario_actual)])

    Puesta en el router y no endpoint por endpoint: así un endpoint nuevo que
    alguien agregue mañana nace protegido. Proteger de a uno hace que el que
    se olvida quede abierto sin que nadie lo note.

    401 y no 403: 401 es "no sé quién sos", 403 es "sé quién sos pero no
    podés". Acá el problema es siempre el primero.
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Necesitás iniciar sesión")

    token = authorization.replace("Bearer ", "").strip()

    try:
        datos = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        # Cubre token vencido, firma inválida y texto que no es un JWT. Al
        # cliente le da lo mismo cuál de los tres: tiene que volver a entrar.
        raise HTTPException(status_code=401, detail="Sesión inválida o vencida")

    usuario = db.query(AuthUsuario).filter(
        AuthUsuario.id == datos.get("sub"),
        AuthUsuario.activo == True,
    ).first()

    if not usuario:
        # El token era válido pero el usuario ya no existe o fue desactivado.
        # Se rechaza igual: firmar un token no es un permiso permanente.
        raise HTTPException(status_code=401, detail="Sesión inválida o vencida")

    return usuario


def exigir_admin(usuario: AuthUsuario = Depends(usuario_actual)) -> AuthUsuario:
    """Para lo que administra usuarios: crear cuentas, cambiar roles."""
    if usuario.rol != "admin":
        raise HTTPException(status_code=403, detail="Necesitás permisos de administrador")
    return usuario