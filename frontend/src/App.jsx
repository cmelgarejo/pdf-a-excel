import { useState, useEffect } from 'react'
import DocumentoList from './components/DocumentoList.jsx'
import DocumentoForm from './components/DocumentoForm.jsx'
import MapeoColumnaList from './components/MapeoColumnaList.jsx'
import MapeoColumnaForm from './components/MapeoColumnaForm.jsx'
import ChatNavegacion from './components/ChatNavegacion.jsx'
import Login from './components/Login.jsx'
import { verificarSesion, salir } from './api/sesion'

/**
 * Pantalla principal de un sistema con varias entidades.
 * Arriba, una pestaña por entidad; abajo, su lista o su formulario.
 * El orden de las pestañas sigue las dependencias entre entidades.
 */
const ENTIDADES = ['Documento', 'MapeoColumna']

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
          <p className="nx-sub">Cargá un PDF y consultá sus grillas detectadas. En la vista previa podés seleccionar visualmente las columnas que necesitás mapear; luego administrá esos mapeos.</p>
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
            {nombre === 'MapeoColumna' ? 'Mapeo de columnas' : nombre}
          </button>
        ))}
      </nav>

      <main>
        {vista === 'lista' ? (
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

      <ChatNavegacion onFiltro={aplicarFiltro} onIr={irA} />
    </div>
  )
}
