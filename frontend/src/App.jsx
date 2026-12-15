import { useState, useEffect } from 'react'
import DocumentoList from './components/DocumentoList.jsx'
import DocumentoForm from './components/DocumentoForm.jsx'
import MapeoColumnaList from './components/MapeoColumnaList.jsx'
import MapeoColumnaForm from './components/MapeoColumnaForm.jsx'
import ChatNavegacion from './components/ChatNavegacion.jsx'
import Login from './components/Login.jsx'
import { verificarSesion, salir } from './api/sesion'

function OpenAIConnector() {
  const [apiKey, setApiKey] = useState('')
  const [mensaje, setMensaje] = useState('')
  const [guardando, setGuardando] = useState(false)

  async function guardar(evento) {
    evento.preventDefault()
    setGuardando(true)
    setMensaje('')
    try {
      const base = import.meta.env.VITE_API_URL || ''
      const respuesta = await fetch(`${base}/documentos/conector-openai`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ api_key: apiKey }),
      })
      if (!respuesta.ok) throw new Error('No se pudo guardar la configuración')
      setApiKey('')
      setMensaje('API key configurada para esta sesión del servidor.')
    } catch (error) {
      setMensaje(error.message)
    } finally {
      setGuardando(false)
    }
  }

  return <form onSubmit={guardar}>
    <label htmlFor="openai-api-key">API key</label>
    <input id="openai-api-key" type="password" autoComplete="new-password" value={apiKey} onChange={e => setApiKey(e.target.value)} required style={{ display: 'block', width: '100%', margin: '8px 0 12px' }} />
    <button className="nx-button" type="submit" disabled={guardando}>{guardando ? 'Guardando…' : 'Configurar conector'}</button>
    {mensaje && <p role="status">{mensaje}</p>}
  </form>
}

/**
 * Pantalla principal de un sistema con varias entidades.
 * Arriba, una pestaña por entidad; abajo, su lista o su formulario.
 * El orden de las pestañas sigue las dependencias entre entidades.
 */
const ENTIDADES = ['Documento', 'MapeoColumna', 'ConectorOpenAI']

export default function App() {
  const [usuario, setUsuario] = useState(null)
  const [verificando, setVerificando] = useState(true)

  useEffect(() => {
    verificarSesion()
      .then(u => setUsuario(u))
      .finally(() => setVerificando(false))
  }, [])

  useEffect(() => {
    function alVencer() {
      setUsuario(null)
      setVista('lista')
    }
    window.addEventListener('sesion-vencida', alVencer)
    return () => window.removeEventListener('sesion-vencida', alVencer)
  }, [])

  async function cerrarSesion() {
    await salir()
    setUsuario(null)
  }

  const [entidad, setEntidad] = useState(ENTIDADES[0])
  const [vista, setVista] = useState('lista')
  const [itemEditando, setItemEditando] = useState(null)
  const [refrescar, setRefrescar] = useState(0)
  const [filtro, setFiltro] = useState(null)

  const filtroActivo = filtro && filtro.entidad === entidad
    ? { ...filtro, onLimpiar: () => setFiltro(null) }
    : null

  function cambiarEntidad(nueva) {
    setEntidad(nueva)
    setVista('lista')
    setItemEditando(null)
    setFiltro(null)
    setRefrescar(r => r + 1)
  }

  function aplicarFiltro(resultado) {
    setFiltro(resultado)
  }

  function irA(nuevaEntidad, nuevaVista) {
    if (!ENTIDADES.includes(nuevaEntidad)) return
    setEntidad(nuevaEntidad)
    setItemEditando(null)
    setVista(nuevaVista || 'lista')
    setRefrescar(r => r + 1)
  }

  function abrirNuevo() {
    setItemEditando(null)
    setVista('form')
  }

  function abrirEditar(item) {
    setItemEditando(item)
    setVista('form')
  }

  function mapearColumnaSeleccionada(columna) {
    setEntidad('MapeoColumna')
    setItemEditando(columna)
    setVista('form')
  }

  function volverALista() {
    setVista('lista')
    setRefrescar(r => r + 1)
  }

  if (verificando) return null
  if (!usuario) return <Login onEntrar={setUsuario} />

  const Lista = entidad === 'Documento' ? DocumentoList : MapeoColumnaList
  const Formulario = entidad === 'Documento' ? DocumentoForm : MapeoColumnaForm

  return (
    <div className="nx-shell">
      <header style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16, marginBottom: 20 }}>
        <div>
          <h1 className="nx-title">PDF a Excel</h1>
          <p className="nx-sub">En Documentos, consultá las grillas detectadas: cada una tiene su propia pestaña y muestra su vista previa al seleccionarla. También podés elegir las columnas que necesitás mapear y luego administrar esos mapeos.</p>
        </div>
        <button type="button" className="nx-button" onClick={cerrarSesion}>
          Cerrar sesión
        </button>
      </header>

      <nav className="nx-nav" aria-label="Secciones">
        {ENTIDADES.map(nombre => (
          <button
            key={nombre}
            type="button"
            className={`nx-tab${entidad === nombre ? ' on' : ''}`}
            aria-current={entidad === nombre ? 'page' : undefined}
            onClick={() => cambiarEntidad(nombre)}
          >
            {nombre === 'MapeoColumna' ? 'Mapeo de columnas' : nombre === 'ConectorOpenAI' ? 'Conector OpenAI' : nombre}
          </button>
        ))}
      </nav>

      <main>
        {entidad === 'ConectorOpenAI' ? (
          <section className="nx-card" style={{ padding: 20, maxWidth: 600 }}>
            <h2>Conector OpenAI</h2>
            <p>Configurá una API key para solicitar instrucciones visuales de detección de grillas en PDF. La clave se mantiene en memoria en el servidor y se pierde al reiniciarlo.</p>
            <OpenAIConnector />
          </section>
        ) : vista === 'lista' ? (
          <Lista
            refrescar={refrescar}
            onNuevo={abrirNuevo}
            onEditar={abrirEditar}
            onMapearColumna={mapearColumnaSeleccionada}
            filtro={filtroActivo}
          />
        ) : (
          <Formulario
            item={itemEditando}
            onGuardado={volverALista}
            onCancelar={volverALista}
          />
        )}
      </main>

      {entidad !== 'ConectorOpenAI' && <ChatNavegacion onFiltro={aplicarFiltro} onIr={irA} />}
    </div>
  )
}
