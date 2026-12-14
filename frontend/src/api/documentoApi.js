import { headersAuth, borrarToken } from './sesion'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const BASE = '/api/v1/documentos/'

/**
 * Cliente de API para Documento. Las rutas de acá NO se adivinaron —
 * vienen exactas del generador de backend (Fase 11, Etapa 1), para
 * garantizar que coincidan de verdad con lo que expone la API.
 */

function verificarSesion(res) {
  // El token venció o fue revocado mientras se usaba la aplicación.
  //
  // Se borra el token y se AVISA a la aplicación, que muestra el login sin
  // volver a pedir la página. Antes acá había un window.location.reload():
  // la recarga volvía a arrancar la app, el token seguía sin servir, y se
  // recargaba de nuevo — la pantalla quedaba parpadeando sin dejar tocar
  // nada, y ni siquiera se podía llegar al login para arreglarlo.
  //
  // Una recarga como forma de cambiar de pantalla siempre corre ese riesgo:
  // si la condición que la disparó sigue ahí después de recargar, no para.
  if (res.status === 401) {
    borrarToken()
    window.dispatchEvent(new Event('sesion-vencida'))
    throw new Error('Tu sesión venció')
  }
}

/**
 * Extrae el motivo real del rechazo.
 *
 * El campo donde viaja el detalle cambia por stack: FastAPI usa "detail",
 * Express usa "error", Laravel usa "message". Se prueban todos, empezando por
 * el que declaró este backend. Un frontend que sólo conoce el suyo muestra
 * "No se pudo crear" cuando el backend ya explicó qué pasó — y eso es
 * justamente lo que el usuario necesita para corregir.
 */
async function motivoDelError(res, porDefecto) {
  try {
    const datos = await res.json()
    for (const campo of ['detail', 'detail', 'error', 'message']) {
      if (typeof datos?.[campo] === 'string') return datos[campo]
    }
    // Errores de validación de Pydantic: vienen como lista de objetos
    if (Array.isArray(datos?.detail)) {
      const partes = datos.detail
        .map(d => {
          const campo = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : ''
          return campo ? campo + ': ' + d.msg : d.msg
        })
        .filter(Boolean)
      if (partes.length) return partes.join(' · ')
    }
  } catch (e) {
    // La respuesta no era JSON: nos quedamos con el mensaje por defecto
  }
  return porDefecto
}

export async function listar(filtros) {
  // Los filtros viajan como JSON en la querystring. Es la estructura que
  // devuelve el asistente de Nuxflow, así que no hay que traducir nada.
  let url = `${API_URL}${BASE}`
  if (filtros && filtros.length) {
    url += '?filtros=' + encodeURIComponent(JSON.stringify(filtros))
  }
  const res = await fetch(url, { headers: { ...headersAuth() } })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo obtener la lista'))
  return res.json()
}

export async function obtener(id) {
  const res = await fetch(`${API_URL}${BASE}${id}`, { headers: { ...headersAuth() } })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo obtener el registro'))
  return res.json()
}

export async function crear(data) {
  const res = await fetch(`${API_URL}${BASE}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...headersAuth() },
    body: JSON.stringify(data),
  })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo crear'))
  return res.json()
}

export async function actualizar(id, data) {
  const res = await fetch(`${API_URL}${BASE}${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', ...headersAuth() },
    body: JSON.stringify(data),
  })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo actualizar'))
  return res.json()
}



export async function subir(archivo, nombre) {
  if (!archivo) throw new Error('Falta el archivo')
  const datos = new FormData()
  datos.append('archivo', archivo)
  if (nombre) datos.append('nombre', nombre)
  const res = await fetch(`${API_URL}${BASE}subir`, {
    method: 'POST',
    headers: { ...headersAuth() },
    body: datos,
  })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo subir el archivo'))
  return res.json()
}

export async function eliminar(id) {
  const res = await fetch(`${API_URL}${BASE}${id}`, {
    method: 'DELETE',
    headers: { ...headersAuth() },
  })
  verificarSesion(res)
  if (!res.ok) throw new Error(await motivoDelError(res, 'No se pudo eliminar'))
  return res
}
