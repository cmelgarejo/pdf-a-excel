import { useState } from 'react'
import * as api from '../api/mapeocolumnaApi.js'

export default function MapeoColumnaForm({ item, onGuardado, onCancelar }) {
  // Se mantiene compatibilidad con registros anteriores que usaban numero_grilla.
  const editando = item?.id != null
  const [form, setForm] = useState({
    nombre: item?.nombre || '',
    columna_entrada: item?.columna_entrada || item?.encabezado || '',
    columna_salida: item?.columna_salida || '',
    indice_grilla_pdf: item?.indice_grilla_pdf ?? item?.numero_grilla ?? '',
  })
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(e) {
    e.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      const valor = form.indice_grilla_pdf === '' ? null : Number(form.indice_grilla_pdf)
      if (valor !== null && (!Number.isInteger(valor) || valor < 1)) {
        throw new Error('El índice de grilla debe ser un número entero mayor o igual a 1.')
      }

      const data = {
        nombre: form.nombre,
        columna_entrada: form.columna_entrada,
        columna_salida: form.columna_salida,
        indice_grilla_pdf: valor,
      }
      if (editando) {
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
          <h2>{editando ? 'Editar mapeo' : 'Nuevo mapeo de columna'}</h2>
        </div>
        <div className="nx-card-body">
          {error && <div className="nx-error" role="alert">{error</div>}

          <div className="nx-field">
            <label htmlFor="nombre">Nombre del mapeo</label>
            <input id="nombre" type="text" placeholder="Ej.: Fecha de emisión" value={form.nombre} onChange={e => setForm({ ...form, nombre: e.target.value })} />
          </div>
          <div className="nx-field">
            <label htmlFor="columna_entrada">columna entrada</label>
            <input id="columna_entrada" type="text" value={form.columna_entrada} onChange={e => setForm({ ...form, columna_entrada: e.target.value })} />
          </div>
          {item?.encabezado != null && (
            <p className="nx-selection-note" role="status">Columna seleccionada: {item.encabezado || item.columna_entrada || '(sin encabezado)'}</p>
          )}
          <div className="nx-field">
            <label htmlFor="columna_salida">columna salida</label>
            <input id="columna_salida" type="text" value={form.columna_salida} onChange={e => setForm({ ...form, columna_salida: e.target.value })} />
          </div>
          <div className="nx-field">
            <label htmlFor="indice_grilla_pdf">índice de grilla PDF</label>
            <input id="indice_grilla_pdf" type="number" min="1" step="1" value={form.indice_grilla_pdf} onChange={e => setForm({ ...form, indice_grilla_pdf: e.target.value })} />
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
