import { useState } from 'react'
import * as api from '../api/mapeocolumnaApi.js'


export default function MapeoColumnaForm({ item, onGuardado, onCancelar }) {
  const [form, setForm] = useState({ nombre: item?.nombre || '', columna_entrada: item?.columna_entrada || '', columna_salida: item?.columna_salida || '' })
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState(null)



  async function handleSubmit(e) {
    e.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      if (item) {
        await api.actualizar(item.id, form)
      } else {
        await api.crear(form)
      }
      onGuardado()
    } catch (err) {
      setError(err.message)
    } finally {
      setGuardando(false)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="nx-card">
        <div className="nx-card-head">
          <h2>{item ? 'Editar' : 'Nuevo'} MapeoColumna</h2>
        </div>
        <div className="nx-card-body">
          {error && <div className="nx-error">{error}</div>}

      <div className="nx-field">
        <label htmlFor="nombre">nombre</label>
        <input
          id="nombre"
          type="text"
          value={form.nombre}
          onChange={e => setForm({ ...form, nombre: e.target.value })}
        />
      </div>
      <div className="nx-field">
        <label htmlFor="columna_entrada">columna entrada</label>
        <input
          id="columna_entrada"
          type="text"
          value={form.columna_entrada}
          onChange={e => setForm({ ...form, columna_entrada: e.target.value })}
        />
      </div>
      <div className="nx-field">
        <label htmlFor="columna_salida">columna salida</label>
        <input
          id="columna_salida"
          type="text"
          value={form.columna_salida}
          onChange={e => setForm({ ...form, columna_salida: e.target.value })}
        />
      </div>

          <div className="nx-btnrow">
            <button type="submit" className="nx-btn primary" disabled={guardando}>
              {guardando ? 'Guardando...' : 'Guardar'}
            </button>
            <button type="button" className="nx-btn" onClick={onCancelar}>
              Cancelar
            </button>
          </div>
        </div>
      </div>
    </form>
  )
}