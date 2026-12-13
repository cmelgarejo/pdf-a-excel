const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const CLAVE = 'sesion_token'

/**
 * Único lugar del frontend que sabe dónde vive el token.
 *
 * Si mañana cambia —de localStorage a una cookie, por ejemplo— se cambia acá
 * y nada más en toda la aplicación se entera.
 */

export function guardarToken(token) {
  localStorage.setItem(CLAVE, token)
}

export function leerToken() {
  return localStorage.getItem(CLAVE)
}

export function borrarToken() {
  localStorage.removeItem(CLAVE)
}

/**
 * Header de autorización, o un objeto vacío si no hay sesión.
 * Se puede esparcir siempre sin preguntar: `headers: { ...headersAuth() }`.
 */
export function headersAuth() {
  const token = leerToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export async function login(email, password) {
  const res = await fetch(`${API_URL}/api/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
  const datos = await res.json()
  if (!res.ok) throw new Error(datos.detail || 'No se pudo iniciar sesión')
  guardarToken(datos.token)
  return datos.usuario
}

/**
 * Pregunta al backend de quién es el token guardado.
 *
 * Se llama al cargar la página. Si el token venció o fue revocado se descarta,
 * en vez de dejar la aplicación abierta con una sesión que ya no existe.
 */
export async function verificarSesion() {
  const token = leerToken()
  if (!token) return null
  try {
    const res = await fetch(`${API_URL}/api/v1/auth/yo`, {
      headers: { Authorization: `Bearer ${token}` },
    })
    if (!res.ok) { borrarToken(); return null }
    return await res.json()
  } catch {
    // La API no responde. Se borra el token igual y se muestra el login.
    //
    // Antes se conservaba, pensando en un corte pasajero. Pero si la API no
    // contesta, la aplicación no puede hacer nada útil con ese token: cada
    // pedido iba a fallar. Mejor pedir la sesión de nuevo — si el corte era
    // pasajero, entrar cuesta un login; si no, al menos se ve una pantalla
    // que funciona en vez de una que parpadea.
    borrarToken()
    return null
  }
}

export async function salir() {
  borrarToken()
}