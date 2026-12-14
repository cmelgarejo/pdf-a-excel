import { useState } from 'react'
import * as api from '../api/mapeocolumnaApi.js'

export default function MapeoColumnaForm({ item, onGuardado, onCancelar }) {
  // La API persiste este campo como numero_grilla. También aceptamos el nombre
  // anterior al cargar registros para que los existentes sigan editándose.
  const [form, setForm] = useState({
    nombre: item?.nombre || '',
    columna_entrada: item?.columna_entrada || '',
    columna_salida: item?.columna_salida || '',
    numero_grilla: item?.numero_grilla ?? item?.indice_grilla_pdf ?? '',
  })
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(e) {
    e.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      const valor = form.numero_grilla === '' ? null : Number(form.numero_grilla)
      if (valor !== null && (!Number.isInteger(valor) || valor < 1)) {
        throw new Error('El índice de grilla debe ser un número entero mayor o igual a 1.')
      }

      const data = {
        nombre: form.nombre,
        columna_entrada: form.columna_entrada,
        columna_salida: form.columna_salida,
        numero_grilla: valor,
      }
      if (item) {
        await api.actualizar(item.id, data)
      } else {
        await api.crear(data)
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
            <input id="nombre" type="text" value={form.nombre} onChange={e => setForm({ ...form, nombre: e.target.value })} />
          </div>
          <div className="nx-field">
            <label htmlFor="columna_entrada">columna entrada</label>
            <input id="columna_entrada" type="text" value={form.columna_entrada} onChange={e => setForm({ ...form, columna_entrada: e.target.value })} />
          </div>
          <div className="nx-field">
            <label htmlFor="columna_salida">columna salida</label>
            <input id="columna_salida" type="text" value={form.columna_salida} onChange={e => setForm({ ...form, columna_salida: e.target.value })} />
          </div>
          <div className="nx-field">
            <label htmlFor="numero_grilla">índice de grilla PDF</label>
            <input id="numero_grilla" type="number" min="1" step="1" value={form.numero_grilla} onChange={e => setForm({ ...form, numero_grilla: e.target.value })} />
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
