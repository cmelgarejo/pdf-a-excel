from sqlalchemy import text

from app.database import SessionLocal
from app.models.auth_usuario import AuthUsuario
from app.core.security import hash_password
from app.core.config import settings


def crear_admin_inicial() -> None:
    """
    Crea el primer administrador si no hay ningún usuario.

    Sin esto el sistema saldría cerrado para siempre: hace falta un admin para
    crear usuarios, y hace falta un usuario para ser admin.

    Sólo actúa con la tabla VACÍA. Una vez que existe un usuario, cambiar el
    .env no hace nada — si así no fuera, cualquiera con acceso al archivo
    podría fabricarse un administrador.

    La contraseña sale del .env y no se genera acá. Antes se generaba al azar
    y se imprimía una única vez en el log: dentro de Docker ese mensaje se
    perdía en el buffer de salida y la contraseña quedaba irrecuperable, con
    el sistema cerrado para siempre. Un dato que hace falta después no puede
    vivir en un mensaje efímero.
    """
    if not settings.ADMIN_PASSWORD.strip():
        print("=" * 62)
        print("  NO SE CREÓ EL ADMINISTRADOR")
        print("  Falta ADMIN_PASSWORD en el archivo .env.")
        print("  Ponela, borrá la base y reiniciá para que se cree.")
        print("=" * 62)
        return

    db = SessionLocal()
    try:
        # Actualiza instalaciones existentes: create_all no agrega columnas
        # a tablas ya creadas, y el modelo AuthUsuario requiere pi_key.
        db.execute(text("ALTER TABLE auth_usuarios ADD COLUMN IF NOT EXISTS pi_key VARCHAR"))
        db.commit()

        if db.query(AuthUsuario).count() > 0:
            return

        db.add(AuthUsuario(
            email=settings.ADMIN_EMAIL.strip(),
            nombre="Administrador",
            password_hash=hash_password(settings.ADMIN_PASSWORD.strip()),
            rol="admin",
        ))
        db.commit()

        print("=" * 62)
        print("  ADMINISTRADOR CREADO")
        print(f"  Email: {settings.ADMIN_EMAIL.strip()}")
        print("  La contraseña es la de ADMIN_PASSWORD en el .env")
        print("=" * 62)

    except Exception as e:
        # No se corta el arranque: sin admin el sistema queda inutilizable,
        # pero uno que no levanta es peor. El mensaje queda visible.
        print(f"No se pudo crear el administrador inicial: {e}")
    finally:
        db.close()