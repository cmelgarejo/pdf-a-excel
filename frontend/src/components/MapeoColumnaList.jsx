import { useEffect, useState } from 'react'
import * as api from '../api/mapeocolumnaApi.js'

export default function MapeoColumnaList({ onNuevo, onEditar, filtro }) {
  const [items, setItems] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)

  // El filtro llega del asistente ("mostrame los turnos de agosto"). Se
  // recarga la lista cada vez que cambia, y cuando está activo se muestra
  // qué se está filtrando con un botón para volver a ver todo: si no, el
  // usuario ve una lista incompleta sin saber por qué.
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
      <div className="nx-btnrow" style={{ marginTop: 0, marginBottom: 18 }}>
        <button className="nx-btn primary" onClick={onNuevo}>+ Nuevo MapeoColumna</button>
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
          <h2>MapeoColumnas</h2>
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
            <th>columna_entrada</th>
            <th>columna_salida</th>
                <th style={{ textAlign: 'right' }}>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>{item.nombre}</td>
              <td>{item.columna_entrada}</td>
              <td>{item.columna_salida}</td>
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