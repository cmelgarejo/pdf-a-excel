import { useState } from 'react'
import * as api from '../api/documentoApi.js'


export default function DocumentoForm({ item, onGuardado, onCancelar }) {
  const [form, setForm] = useState({ nombre: item?.nombre || '', nombre_archivo: item?.nombre_archivo || '' })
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

  function handleArchivoSeleccionado(e) {
    const archivo = e.target.files?.[0]
    if (archivo) {
      setForm({ ...form, nombre_archivo: archivo.name })
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="nx-card">
        <div className="nx-card-head">
          <h2>{item ? 'Editar' : 'Nuevo'} Documento</h2>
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
        <label htmlFor="archivo">Subir archivo</label>
        <input
          id="archivo"
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleArchivoSeleccionado}
        />
      </div>
      <div className="nx-field">
        <label htmlFor="nombre_archivo">nombre archivo</label>
        <input
          id="nombre_archivo"
          type="text"
          value={form.nombre_archivo}
          onChange={e => setForm({ ...form, nombre_archivo: e.target.value })}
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
