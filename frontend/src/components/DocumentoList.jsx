import { useEffect, useState } from 'react'
import * as api from '../api/documentoApi.js'

export default function DocumentoList({ onNuevo, onEditar, filtro }) {
  const [items, setItems] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)
  const [procesando, setProcesando] = useState(null)

  useEffect(() => {
    cargarLista()
  }, [filtro])

  async function cargarLista() {
    setCargando(true)
    setError(null)
    try {
      const datos = await api.listar(filtro?.filtros)
      setItems(datos)
    } catch (err) {
      setError(err.message)
    } finally {
      setCargando(false)
    }
  }

  async function handleEliminar(id) {
    if (!confirm('¿Seguro que querés eliminar este registro?')) return
    try {
      await api.eliminar(id)
      cargarLista()
    } catch (err) {
      alert('Error al eliminar: ' + err.message)
    }
  }

  async function handleProcesar(item) {
    setProcesando(item.id)
    setError(null)
    try {
      // El cliente de la entidad no expone una función procesar. Invocar el
      // endpoint de procesamiento directamente evita llamar a una función inexistente.
      const baseUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
      const respuesta = await fetch(`${baseUrl}/documentos/${encodeURIComponent(item.id)}/procesar`, {
        method: 'POST',
        credentials: 'include',
      })
      if (!respuesta.ok) {
        const detalle = await respuesta.text()
        throw new Error(detalle || `Error HTTP ${respuesta.status}`)
      }

      const blob = await respuesta.blob()
      const url = URL.createObjectURL(blob)
      const enlace = document.createElement('a')
      enlace.href = url
      enlace.download = `${(item.nombre || 'documento').replace(/[\\/:*?"<>|]/g, '_')}.xlsx`
      document.body.appendChild(enlace)
      enlace.click()
      enlace.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError('No se pudo procesar el documento: ' + err.message)
    } finally {
      setProcesando(null)
    }
  }

  return (
    <div>
      <div className="nx-btnrow" style={{ marginTop: 0, marginBottom: 18 }}>
        <button className="nx-btn primary" onClick={onNuevo}>+ Nuevo Documento</button>
      </div>

      {error && <div className="nx-error">{error}</div>}

      {filtro && (
        <div className="nx-filtro">
          <span>Mostrando: <strong>{filtro.explicacion}</strong></span>
          <button className="nx-btn sm" onClick={() => filtro.onLimpiar && filtro.onLimpiar()}>
            Ver todos
          </button>
        </div>
      )}

      <div className="nx-card">
        <div className="nx-card-head">
          <h2>Documentos</h2>
        </div>
        {cargando ? (
          <div className="nx-loading">Cargando...</div>
        ) : items.length === 0 ? (
          <div className="nx-empty">No hay registros todavía.</div>
        ) : (
          <table className="nx-table">
            <thead>
              <tr>
                <th>nombre</th>
                <th>nombre_archivo</th>
                <th style={{ textAlign: 'right' }}>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>{item.nombre}</td>
                  <td>{item.nombre_archivo}</td>
                  <td>
                    <div className="nx-acciones">
                      <button
                        className="nx-btn sm primary"
                        onClick={() => handleProcesar(item)}
                        disabled={procesando !== null}
                      >
                        {procesando === item.id ? 'Procesando...' : 'Procesar y descargar Excel'}
                      </button>
                      <button className="nx-btn sm" onClick={() => onEditar(item)}>Editar</button>
                      <button className="nx-btn sm" onClick={() => handleEliminar(item.id)}>Eliminar</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
