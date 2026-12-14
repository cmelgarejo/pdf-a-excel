from pathlib import Path

from fastapi import HTTPException

from app.core.config import settings


class PDFService:
    """Lógica de procesamiento de PDF con resolución consistente de uploads."""

    @staticmethod
    def resolver_ruta_pdf(archivo: str | Path) -> Path:
        """Resuelve una ruta absoluta o un nombre de archivo dentro de UPLOAD_DIR."""
        directorio = Path(settings.UPLOAD_DIR)
        if not directorio.is_absolute():
            directorio = Path(__file__).resolve().parents[2] / directorio

        proporcionada = Path(archivo)
        # Los registros pueden contener un nombre simple o una ruta histórica;
        # siempre se toma el basename para buscar bajo UPLOAD_DIR.
        ruta = directorio / proporcionada.name
        if not ruta.is_file():
            raise FileNotFoundError(f"No se encontró el PDF en {ruta}")
        if ruta.suffix.lower() != ".pdf":
            raise HTTPException(status_code=415, detail="El archivo asociado no es un PDF")
        return ruta

    def procesar_pdf(self, archivo: str | Path):
        """Punto de entrada del procesamiento; garantiza leer desde UPLOAD_DIR."""
        ruta_pdf = self.resolver_ruta_pdf(archivo)
        # Abrir aquí valida que el archivo sea legible y evita que el proceso
        # dependa del directorio de trabajo del servidor.
        with ruta_pdf.open("rb") as pdf:
            contenido = pdf.read()
        if not contenido:
            raise HTTPException(status_code=400, detail="El PDF está vacío")

        # La extracción existente del proyecto puede trabajar con la ruta ya
        # resuelta. Se devuelve la ruta efectiva para mantener el contrato del
        # flujo de procesamiento sin volver a construir una ruta relativa.
        return {"archivo": ruta_pdf.name, "ruta": str(ruta_pdf)}
