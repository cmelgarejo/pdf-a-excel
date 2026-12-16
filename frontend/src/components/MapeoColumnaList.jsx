import { useEffect, useState } from 'react'
import * as api from '../api/mapeocolumnaApi.js'

export default function MapeoColumnaList({ onNuevo, onEditar, filtro }) {
  const [items, setItems] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)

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

  return (
    <div>
      <div className="nx-btnrow nx-page-actions">
        <button type="button" className="nx-btn primary" onClick={onNuevo}>+ Nuevo mapeo</button>
      </div>

      {error && <div className="nx-error" role="alert">{error}</div>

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
          <h2>Mapeos de columnas</h2>
        </div>
        {cargando ? (
          <div className="nx-loading" role="status" aria-live="polite">Cargando mapeos…</div>
        ) : items.length === 0 ? (
          <div className="nx-empty"><strong>No hay mapeos todavía</strong><p style={{ marginTop: 6 }}>Creá un mapeo para reutilizar columnas al procesar documentos.</p></div>
        ) : (
          <table className="nx-table">
            <thead>
              <tr>
                <th>nombre</th>
                <th>columna_entrada</th>
                <th>columna_salida</th>
                <th>índice de grilla PDF</th>
                <th style={{ textAlign: 'right' }}>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>{item.nombre}</td>
                  <td>{item.columna_entrada}</td>
                  <td>{item.columna_salida}</td>
                  <td>{item.indice_grilla_pdf ?? item.numero_grilla ?? ''}</td>
                  <td>
                    <div className="nx-acciones">
                      <button className="nx-btn sm" onClick={() => onEditar(item)}>Editar</button>
                      <button className="nx-btn sm danger" onClick={() => handleEliminar(item.id)}>Eliminar</button>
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
