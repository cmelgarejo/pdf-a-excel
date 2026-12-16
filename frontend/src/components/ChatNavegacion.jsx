import { useState } from 'react'

/**
 * Chat de navegación del sistema.
 *
 * Reconoce el nombre de cada entidad (con o sin acentos, singular o plural) y
 * cambia de pantalla. No consulta datos ni usa IA: navegar es determinista.
 */
const ENTIDADES = ['Documento', 'MapeoColumna']
const ESQUEMA = [{"nombre": "Documento", "campos": [{"nombre": "nombre_archivo", "tipo": "str", "obligatorio": false}], "pertenece_a": []}, {"nombre": "MapeoColumna", "campos": [{"nombre": "columna_entrada", "tipo": "str", "obligatorio": false}, {"nombre": "columna_salida", "tipo": "str", "obligatorio": false}], "pertenece_a": []}]

// A qué Nuxflow le consulta este sistema. Sale del .env del proyecto, así que
// el mismo código sirve en desarrollo y en producción cambiando una línea.
const NUXFLOW_URL = import.meta.env.VITE_NUXFLOW_URL || 'http://localhost:8000'
const NUXFLOW_TOKEN = import.meta.env.VITE_NUXFLOW_TOKEN || ''

// Palabras que suelen acompañar la intención de crear algo nuevo
const VERBOS_ALTA = ['cargar', 'crear', 'nuevo', 'nueva', 'agregar', 'alta',
                     'registrar', 'carga', 'crea', 'agrega', 'registra']

// Palabras que indican que el usuario quiere CONSULTAR datos, no navegar
const VERBOS_CONSULTA = ['mostrame', 'muestrame', 'buscar', 'busca', 'listar',
                         'lista', 'cuales', 'cuanto', 'filtrar', 'mayor', 'menor',
                         'entre', 'desde', 'hasta', 'con mas', 'con menos',
                         // Un mes es un criterio aunque no venga con verbo ni
                         // número: "turnos de agosto" es una consulta, no una
                         // orden de navegación. Sin esto la navegación local
                         // encontraba la palabra "turno" en la frase y cambiaba
                         // de pantalla sin filtrar nada — respondía "Yendo a
                         // Turno" a alguien que estaba pidiendo datos.
                         'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
                         'julio', 'agosto', 'septiembre', 'setiembre', 'octubre',
                         'noviembre', 'diciembre', 'hoy', 'ayer', 'esta semana',
                         'este mes', 'este ano', 'ultimo', 'ultima', 'ultimos',
                         'ultimas', 'pendiente', 'pendientes']

function normalizar(texto) {
  return texto
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')   // saca acentos
    .trim()
}

export default function ChatNavegacion({ onNavegar, onConsultar }) {
  const [abierto, setAbierto] = useState(false)
  const [texto, setTexto] = useState('')
  const [cargando, setCargando] = useState(false)
  const [mensajes, setMensajes] = useState([
    { de: 'sistema', txt: 'Escribí a dónde querés ir. Por ejemplo: "llevame a ' +
      ENTIDADES[0].toLowerCase() + 's" o "cargar ' + ENTIDADES[0].toLowerCase() + '".' }
  ])

  function interpretar(entrada) {
    const t = normalizar(entrada)

    // ¿Menciona alguna entidad? Se compara sin acentos y sin la 's' final,
    // así "asientos", "Asiento" y "asiento" caen todos en la misma pantalla.
    const encontrada = ENTIDADES.find(e => {
      const n = normalizar(e)
      return t.includes(n) || t.includes(n + 's')
    })

    if (!encontrada) {
      return {
        respuesta: 'No reconocí a qué pantalla querés ir. Las disponibles son: ' +
                   ENTIDADES.join(', ') + '.',
        accion: null,
      }
    }

    const esAlta = VERBOS_ALTA.some(v => t.includes(v))
    return {
      respuesta: esAlta
        ? 'Abriendo el formulario de ' + encontrada + '.'
        : 'Yendo a ' + encontrada + '.',
      accion: { entidad: encontrada, vista: esAlta ? 'form' : 'lista' },
    }
  }

  // ¿La pregunta pide DATOS o sólo cambiar de pantalla? Si menciona un
  // criterio (un monto, un mes, un "mayor a"), es una consulta y hay que
  // preguntarle a Nuxflow. Si no, la resuelve la navegación local.
  function pareceConsulta(t) {
    const n = normalizar(t)
    return VERBOS_CONSULTA.some(v => n.includes(v)) || /\d/.test(n)
  }

  // FASE 14: preguntas sobre CÓMO usar el sistema. También van a Nuxflow,
  // que las responde con el esquema del propio sistema.
  //
  // Antes ni salían del navegador: la navegación local buscaba un nombre de
  // entidad en la frase y, si lo encontraba, cambiaba de pantalla. A "¿cómo
  // cargo un turno?" respondía yendo a Turno, sin explicar nada.
  const SEÑALES_AYUDA = [
    'como ', 'que es ', 'para que ', 'donde ', 'no puedo', 'no se puede',
    'no me deja', 'no encuentro', 'no entiendo', 'ayuda', 'explicame',
    'que campos', 'que datos', 'que necesito', 'sirve', 'se usa',
    'por donde empiezo', 'en que orden',
  ]
  function pareceAyuda(t) {
    const n = ' ' + normalizar(t) + ' '
    return SEÑALES_AYUDA.some(s => n.includes(s))
  }

  async function consultarANuxflow(entrada) {
    setCargando(true)
    try {
      const res = await fetch(NUXFLOW_URL + '/asistente', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          token: NUXFLOW_TOKEN,
          pregunta: entrada,
          entidades: ESQUEMA,
        }),
      })
      if (!res.ok) throw new Error('El asistente no está disponible ahora')
      const filtro = await res.json()

      // FASE 14: la respuesta puede ser una explicación de cómo usar el
      // sistema, no un filtro. Se muestra tal cual, sin navegar a ningún lado.
      if (filtro.tipo === 'ayuda' || !filtro.entidad) {
        setMensajes(m => [...m, { de: 'sistema', txt: filtro.explicacion }])
        return
      }

      // Se muestra QUÉ se va a buscar antes de traer nada. En un sistema
      // contable, datos mal filtrados sin aviso son peores que ningún dato.
      setMensajes(m => [...m, {
        de: 'sistema',
        txt: 'Voy a buscar: ' + filtro.explicacion,
      }])
      onConsultar && onConsultar(filtro)
      onNavegar(filtro.entidad, 'lista')
    } catch (err) {
      setMensajes(m => [...m, {
        de: 'sistema',
        txt: 'No pude consultar en este momento: ' + err.message,
      }])
    } finally {
      setCargando(false)
    }
  }

  function enviar() {
    const entrada = texto.trim()
    if (!entrada || cargando) return

    setMensajes(m => [...m, { de: 'usuario', txt: entrada }])
    setTexto('')

    // La ayuda se evalúa PRIMERO: "¿cómo cargo un turno de 3 horas?" tiene un
    // número y pasaría por consulta, cuando lo que pide es una explicación.
    if (pareceAyuda(entrada) || pareceConsulta(entrada)) {
      consultarANuxflow(entrada)
      return
    }

    const { respuesta, accion } = interpretar(entrada)
    setMensajes(m => [...m, { de: 'sistema', txt: respuesta }])
    if (accion) {
      onNavegar(accion.entidad, accion.vista)
    }
  }

  if (!abierto) {
    return (
      <button
        onClick={() => setAbierto(true)}
        className="nx-chat-launch"
        style={{
          position: 'fixed', bottom: 24, right: 24, padding: '12px 20px',
          borderRadius: 24, border: 'none', background: '#2563eb', color: 'white',
          cursor: 'pointer', fontSize: 15, boxShadow: '0 2px 8px rgba(0,0,0,0.2)',
        }}
      >
        <span aria-hidden="true" style={{ marginRight: 8 }}>✦</span>Asistente
      </button>
    )
  }

  return (
    <section className="nx-chat" aria-label="Asistente de navegación" style={{
      position: 'fixed', bottom: 24, right: 24, width: 'min(360px, calc(100vw - 32px)', maxHeight: 480,
      display: 'flex', flexDirection: 'column',
      border: '1px solid var(--line2)', borderRadius: 16, background: 'var(--panel)',
      boxShadow: '0 16px 44px rgba(24,39,63,.2)', overflow: 'hidden', zIndex: 10,
    }}>
      <div className="nx-chat-head" style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: '10px 14px', borderBottom: '1px solid #eee', background: '#f8f9fa',
      }}>
        <strong style={{ fontSize: 14 }}>Asistente</strong>
        <button
          type="button"
          aria-label="Cerrar asistente"
          onClick={() => setAbierto(false)}
          style={{ border: 'none', background: 'transparent', cursor: 'pointer', fontSize: 22, color: 'var(--muted)', padding: '2px 8px' }}
        >
          ×
        </button>
      </div>

      <div className="nx-chat-messages" role="log" aria-live="polite" aria-relevant="additions" style={{ flex: 1, overflowY: 'auto', padding: 12, fontSize: 14 }}>
        {mensajes.map((m, i) => (
          <div
            key={i}
            className={`nx-chat-message${m.de === 'usuario' ? ' user' : ''}`}
            style={{
              marginBottom: 10,
              textAlign: m.de === 'usuario' ? 'right' : 'left',
              color: m.de === 'usuario' ? '#2563eb' : '#333',
            }}
          >
            {m.txt}
          </div>
        ))}
      </div>

      <div className="nx-chat-compose" style={{ display: 'flex', borderTop: '1px solid #eee' }}>
        <input
          aria-label="Escribí una consulta o pantalla"
          value={texto}
          onChange={e => setTexto(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') enviar() }}
          placeholder="¿A dónde querés ir?"
          style={{ flex: 1, padding: 10, border: 'none', outline: 'none', fontSize: 14 }}
        />
        <button
          type="button"
          onClick={enviar}
          disabled={cargando}
          style={{ padding: '10px 16px', border: 'none',
                   background: cargando ? '#94a3b8' : '#2563eb',
                   color: 'white', cursor: cargando ? 'default' : 'pointer' }}
        >
          {cargando ? '...' : 'Ir'}
        </button>
      </div>
    </section>
  )
}