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
 *
 * El orden de las pestañas no es arbitrario: sigue las dependencias entre
 * entidades, así que de izquierda a derecha es el orden en que hay que
 * cargar los datos.
 */
const ENTIDADES = ['Documento', 'MapeoColumna']

export default function App() {
  // Sesión. Este App.jsx REEMPLAZA al del generador de React cuando el
  // sistema tiene varias entidades, y por eso también necesita el login:
  // sin esto, un sistema de 7 entidades abría directo en la lista, pedía
  // datos sin token y mostraba "Tu sesión venció" sin ninguna forma de
  // iniciarla. El de una sola entidad sí lo tenía, así que el problema
  // aparecía únicamente en los sistemas grandes.
  const [usuario, setUsuario] = useState(null)
  const [verificando, setVerificando] = useState(true)

  useEffect(() => {
    verificarSesion()
      .then(u => setUsuario(u))
      .finally(() => setVerificando(false))
  }, [])

  // Si el token deja de servir mientras se usa la aplicación, el cliente de
  // API avisa por acá y volvemos al login. Sin recargar la página: una
  // recarga disparada por una condición que sigue presente después de
  // recargar no para nunca.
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
  const [vista, setVista] = useState('lista')       // 'lista' | 'form'
  const [itemEditando, setItemEditando] = useState(null)
  const [refrescar, setRefrescar] = useState(0)
  // Filtro que viene del asistente. Se guarda acá y no en la lista porque
  // el chat vive en App y la lista se desmonta al cambiar de pestaña.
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

  // El asistente devuelve qué entidad consultar y con qué criterios.
  function aplicarFiltro(resultado) {
    setFiltro(resultado)
  }

  // La usa el chat de navegación: además de cambiar de entidad, puede abrir
  // directamente el formulario de alta ("cargar un movimiento").
  // La usa el chat: cambia de pantalla SIN borrar el filtro, porque cuando
  // viene de una consulta el filtro se acaba de aplicar y navegar es el
  // segundo paso de la misma acción.
  function irA(nuevaEntidad, nuevaVista) {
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

  function volverALista() {
    setVista('lista')
    setRefrescar(r => r + 1)
  }

  // Mientras se comprueba el token no se muestra nada: si apareciera el
  // login por medio segundo y después la aplicación, se vería como un error.
  if (verificando) return null

  if (!usuario) return <Login onEntrar={setUsuario} />

  return (
    <div className="nx-shell">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h1 className="nx-title">{entidad}</h1>
          <p className="nx-sub">Sistema generado por Nuxflow</p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, fontSize: 13 }}>
          <span style={{ color: '#4a5568' }}>
            {usuario.nombre} <span style={{ color: '#a0aec0' }}>({usuario.rol})</span>
          </span>
          <button
            onClick={cerrarSesion}
            style={{
              padding: '6px 12px', borderRadius: 6, border: '1px solid #cbd5e0',
              background: '#fff', color: '#4a5568', fontSize: 12, cursor: 'pointer',
            }}
          >
            Salir
          </button>
        </div>
      </div>

      <nav className="nx-nav">
        {ENTIDADES.map(e => (
          <button
            key={e}
            className={'nx-tab' + (entidad === e ? ' on' : '')}
            onClick={() => cambiarEntidad(e)}
          >
            {e}
          </button>
        ))}
      </nav>

      {entidad === 'Documento' && vista === 'lista' && (
        <DocumentoList key={refrescar} onNuevo={abrirNuevo} onEditar={abrirEditar} filtro={filtroActivo} />
      )}
      {entidad === 'Documento' && vista === 'form' && (
        <DocumentoForm item={itemEditando} onGuardado={volverALista} onCancelar={volverALista} />
      )}
      {entidad === 'MapeoColumna' && vista === 'lista' && (
        <MapeoColumnaList key={refrescar} onNuevo={abrirNuevo} onEditar={abrirEditar} filtro={filtroActivo} />
      )}
      {entidad === 'MapeoColumna' && vista === 'form' && (
        <MapeoColumnaForm item={itemEditando} onGuardado={volverALista} onCancelar={volverALista} />
      )}

      <ChatNavegacion onNavegar={irA} onConsultar={aplicarFiltro} />
    </div>
  )
}