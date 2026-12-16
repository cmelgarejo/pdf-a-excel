import sys
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Toda la configuración en un solo lugar.

    Se lee con pydantic-settings y no con os.getenv() suelto por el código:
    os.getenv sólo ve variables que ya están en el entorno, y el archivo .env
    no las pone ahí. Bajo Docker funciona igual porque 'env_file: .env' las
    carga al entorno, pero corriendo local —como dice el README— os.getenv
    devolvía vacío y el sistema usaba los valores por defecto en silencio.
    """
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/mydb"
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Administrador inicial. El email por defecto NO usa un dominio .local:
    # los validadores de email lo rechazan por ser de uso reservado, y el
    # administrador no podría iniciar sesión nunca.
    ADMIN_EMAIL: str = "admin@admin.com"
    ADMIN_PASSWORD: str = ""

    MODO_DESARROLLO: bool = True
    # Origen del Vite local. Se conserva la posibilidad de configurar varios
    # orígenes mediante CORS_ORIGENES en el entorno.
    # PDF/Excel subidos: bind-mount ./data/uploads en docker-compose.
    UPLOAD_DIR: str = "uploads"

    # Clave del conector OpenAI, configurable mediante OPENAI_API_KEY en .env
    # o en el entorno. Se usa en el servidor para analizar visualmente los PDF;
    # no debe incluirse en respuestas ni registros enviados al cliente.
    OPENAI_API_KEY: str = ""

    CORS_ORIGENES: str = "http://localhost:5175"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
_openai_api_key_actualizada: str | None = None


def actualizar_openai_api_key(api_key: str) -> None:
    """Actualiza en memoria la clave OpenAI usada por el procesamiento."""
    global _openai_api_key_actualizada
    _openai_api_key_actualizada = api_key


def obtener_openai_api_key() -> str:
    """Devuelve la clave actualizada, o la configuración inicial del entorno."""
    if _openai_api_key_actualizada is not None:
        return _openai_api_key_actualizada
    return settings.OPENAI_API_KEY

# El SECRET_KEY no tiene valor por defecto a propósito. Cuando lo tenía,
# el sistema arrancaba igual con la clave de ejemplo y nadie se enteraba: los
# tokens quedaban firmados con una clave que está en el repositorio y que
# cualquiera puede copiar para fabricarse un token válido.
#
# Falla al arrancar, no en la primera petición. Un sistema que arranca y se
# rompe recién cuando alguien intenta entrar es peor que uno que no arranca.
if not settings.SECRET_KEY or len(settings.SECRET_KEY) < 32:
    sys.exit(
        "\nFALTA CONFIGURAR SECRET_KEY en el archivo .env\n"
        "Tiene que tener al menos 32 caracteres. Generá uno con:\n"
        "    python -c \"import secrets; print(secrets.token_urlsafe(48))\"\n"
    )
