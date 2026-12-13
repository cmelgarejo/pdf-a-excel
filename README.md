# PDF to Excel

Aplicación web para cargar un archivo PDF, detectar y extraer los datos de una grilla, mapear sus columnas y descargar el resultado en formato Excel (`.xlsx`).

El proyecto está pensado para separar la interfaz de usuario del procesamiento: **React** gestiona la carga, la revisión y el mapeo; **FastAPI** recibe el PDF, extrae los datos y genera el archivo Excel.

> **Estado del proyecto:** esta documentación describe la arquitectura y el flujo esperado. Como todavía no se proporcionaron archivos de implementación, los nombres de módulos, comandos y endpoints son una propuesta inicial y pueden requerir ajustes.

## Funcionalidades previstas

- Carga de archivos PDF desde la interfaz web.
- Validación del tipo y tamaño del archivo.
- Extracción de tablas o grillas del PDF.
- Vista previa de los datos detectados para facilitar su revisión.
- Mapeo de columnas de entrada a columnas de salida.
- Descarga de los datos procesados como archivo `.xlsx`.
- Separación entre frontend y backend mediante una API REST.

### Flujo general

1. El usuario selecciona y carga un PDF.
2. El backend procesa el archivo y detecta las tablas o grillas.
3. La aplicación muestra los datos extraídos para su revisión.
4. El usuario asigna las columnas de entrada a las columnas de salida.
5. El backend genera el archivo Excel y la aplicación permite descargarlo.

## Requisitos

- **Python** 3.10 o superior.
- **Node.js** 18 o superior y npm.
- Un navegador web moderno.
- Un archivo PDF que contenga datos tabulares.

La extracción de tablas puede variar según el formato del PDF. Los documentos generados digitalmente suelen ser más sencillos de procesar que los PDF escaneados; estos últimos pueden requerir OCR.

## Estructura del proyecto

Como no se adjuntaron archivos, se propone la siguiente estructura:

```text
pdf-to-excel/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/
│   │   ├── services/
│   │   └── schemas/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.jsx
│   ├── package.json
│   └── .env.example
├── .gitignore
└── README.md
```

### Responsabilidades sugeridas

- `backend/app/main.py`: configuración de FastAPI y registro de rutas.
- `backend/app/routers/`: endpoints de carga, extracción y generación del Excel.
- `backend/app/services/`: lógica de lectura de PDF, extracción de datos y creación de `.xlsx`.
- `backend/app/schemas/`: modelos de entrada y salida de la API.
- `frontend/src/components/`: componentes de carga, vista previa y mapeo.
- `frontend/src/services/`: comunicación entre React y FastAPI.

## Instalación

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd pdf-to-excel
```

### 2. Instalar el backend

Crear y activar un entorno virtual:

```bash
cd backend
python -m venv .venv
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

En Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Si el archivo `requirements.txt` todavía no existe, deberá crearse con las dependencias del proyecto. Según la implementación, podrían incluir FastAPI, Uvicorn, una biblioteca de extracción de tablas PDF y una biblioteca para generar archivos Excel.

### 3. Instalar el frontend

En otra terminal:

```bash
cd frontend
npm install
```

## Ejecución en desarrollo

### Backend

Desde el directorio `backend`:

```bash
uvicorn app.main:app --reload
```

Por defecto, la API estará disponible en:

```text
http://localhost:8000
```

La documentación interactiva de FastAPI estará disponible, si está habilitada, en:

```text
http://localhost:8000/docs
```

### Frontend

Desde el directorio `frontend`:

```bash
npm run dev
```

La dirección local se mostrará en la terminal al iniciar el servidor de desarrollo. Si el frontend necesita una URL para la API, se recomienda configurarla mediante una variable de entorno, por ejemplo:

```env
VITE_API_URL=http://localhost:8000
```

El nombre de esta variable depende de cómo se implemente la integración.

## Uso

1. Abrir la aplicación en el navegador.
2. Seleccionar un archivo PDF.
3. Iniciar el procesamiento.
4. Revisar las columnas y filas detectadas.
5. Definir el mapeo entre las columnas de entrada y las columnas del Excel.
6. Confirmar la generación y descargar el archivo `.xlsx`.

### Ejemplo de mapeo

| Columna detectada en el PDF | Columna de salida en Excel |
|---|---|
| `N.º de documento` | `documento` |
| `Fecha` | `fecha` |
| `Descripción` | `descripcion` |
| `Importe` | `importe` |

El mapeo permite definir nombres de salida independientes de los encabezados originales. La implementación puede ampliarse para permitir reordenar columnas, omitir campos o aplicar transformaciones.

## API propuesta

Los endpoints siguientes son una referencia para la implementación; no se garantiza que existan en el proyecto actual.

| Método | Endpoint | Propósito |
|---|---|---|
| `GET` | `/health` | Verificar que el backend esté disponible. |
| `POST` | `/api/extract` | Recibir un PDF y devolver los datos detectados. |
| `POST` | `/api/export` | Recibir datos y mapeo, y generar un archivo `.xlsx`. |

Una respuesta de extracción podría contener una estructura similar a esta:

```json
{
  "columns": ["N.º de documento", "Fecha", "Importe"],
  "rows": [
    ["A-001", "2026-01-15", "125.50"],
    ["A-002", "2026-01-16", "89.00"]
  ]
}
```

## Consideraciones de extracción

- La estructura de los PDF puede cambiar entre documentos, incluso si visualmente parecen similares.
- Las tablas con celdas combinadas, saltos de página o texto escaneado pueden requerir tratamiento adicional.
- Conviene validar los datos detectados antes de generar el Excel.
- Para documentos escaneados puede ser necesario integrar OCR.
- La extracción debería informar errores comprensibles cuando no detecte tablas o el archivo no sea válido.

## Seguridad y manejo de archivos

- Validar en el backend el tipo y tamaño de los archivos recibidos; no depender solo de las validaciones del navegador.
- No ejecutar ni abrir archivos cargados con herramientas no confiables.
- Evitar conservar los PDF y Excel temporales más tiempo del necesario.
- Configurar CORS para permitir únicamente los orígenes autorizados en producción.
- No almacenar información sensible en logs, mensajes de error ni repositorios.
- Definir límites de carga adecuados para el entorno de despliegue.

## Configuración para producción

Antes de desplegar, se recomienda:

- Configurar variables de entorno para URLs y parámetros específicos del entorno.
- Servir el frontend desde un hosting apropiado o detrás de un proxy inverso.
- Usar HTTPS.
- Establecer límites de tamaño y tiempo de procesamiento.
- Revisar la política de retención y eliminación de archivos.
- Añadir pruebas para extracción, mapeo, exportación y manejo de errores.

## Próximos pasos

- Implementar y documentar los endpoints de la API.
- Incorporar la vista previa editable de los datos extraídos.
- Permitir guardar o reutilizar configuraciones de mapeo.
- Añadir soporte de OCR para PDF escaneados.
- Agregar pruebas automatizadas y manejo detallado de errores.
- Definir límites y políticas de almacenamiento para archivos temporales.