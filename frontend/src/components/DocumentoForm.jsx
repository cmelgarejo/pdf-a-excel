import { useState } from 'react'
import * as api from '../api/documentoApi.js'
import ArchivoUpload from './ArchivoUpload.jsx'

export default function DocumentoForm({ item, onGuardado, onCancelar }) {
  const [form, setForm] = useState({ nombre: item?.nombre || '', nombre_archivo: item?.nombre_archivo || '' })
  const [archivo, setArchivo] = useState(null)
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState(null)

  function handleArchivoSeleccionado(seleccionado) {
    if (seleccionado && seleccionado.type !== 'application/pdf') {
      setError('El archivo debe ser un PDF.')
      setArchivo(null)
      return
    }
    setError(null)
    setArchivo(seleccionado)
    if (seleccionado) {
      setForm(actual => ({ ...actual, nombre_archivo: seleccionado.name }))
    }
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      if (item) {
        await api.actualizar(item.id, form)
      } else {
        if (!archivo) {
          throw new Error('Seleccioná un PDF o Excel para subir')
        }
        await api.subir(archivo, form.nombre)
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
          <h2>{item ? 'Editar documento' : 'Nuevo documento'}</h2>
        </div>
        <div className="nx-card-body">
          {error && <div className="nx-error" role="alert">{error}</div>}

          <div className="nx-field">
            <label htmlFor="nombre">nombre</label>
            <input
              id="nombre"
              type="text"
              autoComplete="off"
              placeholder="Ej.: Factura de proveedor"
              value={form.nombre}
              onChange={e => setForm({ ...form, nombre: e.target.value })}
            />
          </div>

          <ArchivoUpload
            archivo={archivo}
            onSeleccionar={handleArchivoSeleccionado}
            deshabilitado={guardando}
          />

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
