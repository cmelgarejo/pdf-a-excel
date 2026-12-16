import { useEffect, useRef, useState } from 'react'
import * as api from '../api/documentoApi.js'
import { headersAuth } from '../api/sesion'

export default function DocumentoList({ onNuevo, onEditar, onMapearColumna, filtro }) {
  const [items, setItems] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)
  const [procesando, setProcesando] = useState(null)
  const [consultandoGrillas, setConsultandoGrillas] = useState(null)
  const [grillasPorDocumento, setGrillasPorDocumento] = useState({})
  const [grillaActivaPorDocumento, setGrillaActivaPorDocumento] = useState({})
  const [selecciones, setSelecciones] = useState({})
  const [validandoSeleccion, setValidandoSeleccion] = useState(null)
  const [seleccionValidada, setSeleccionValidada] = useState({})
  const grillasConsultadas = useRef(new Set())

  const filtrosSerializados = JSON.stringify(filtro?.filtros ?? null)

  useEffect(() => {
    cargarLista()
  }, [filtrosSerializados])

  useEffect(() => {
    items.forEach(item => {
      if (
        item.nombre_archivo?.toLowerCase().endsWith('.pdf') &&
        !grillasConsultadas.current.has(item.id)
      ) {
        grillasConsultadas.current.add(item.id)
        handleVerGrillas(item)
      }
    })
  }, [items])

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

  async function handleVerGrillas(item) {
    setConsultandoGrillas(item.id)
    setError(null)
    try {
      const baseUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
      const respuesta = await fetch(`${baseUrl}/api/v1/documentos/${encodeURIComponent(item.id)}/grillas`, {
        method: 'POST',
        headers: { ...headersAuth() },
      })
      if (!respuesta.ok) {
        const datos = await respuesta.json().catch(() => ({}))
        throw new Error(datos.detail || `Error HTTP ${respuesta.status}`)
      }
      const grillas = (await respuesta.json()).map((grilla, indice) => ({
        ...grilla,
        indice: grilla.indice ?? indice,
      }))
      setGrillasPorDocumento(actual => ({ ...actual, [item.id]: grillas }))
      setGrillaActivaPorDocumento(actual => ({
        ...actual,
        [item.id]: grillas.some(grilla => grilla.indice === actual[item.id])
          ? actual[item.id]
          : grillas[0]?.indice ?? 0,
      }))
    } catch (err) {
      setError('No se pudieron obtener las grillas: ' + err.message)
    } finally {
      setConsultandoGrillas(null)
    }
  }

  function cambiarSeleccion(documentoId, indiceGrilla, indiceColumna, marcada) {
    setSelecciones(actual => {
      const claves = new Set(actual[documentoId] || [])
      const clave = `${indiceGrilla}:${indiceColumna}`
      if (marcada) claves.add(clave)
      else claves.delete(clave)
      return { ...actual, [documentoId]: [...claves] }
    })
    setSeleccionValidada(actual => ({ ...actual, [documentoId]: null }))
  }

  async function handleValidarSeleccion(item) {
    const grillas = grillasPorDocumento[item.id] || []
    const seleccion = (selecciones[item.id] || []).map(clave => {
      const [indice_grilla_pdf, columna] = clave.split(':').map(Number)
      return { indice_grilla_pdf, columna }
    })
    setValidandoSeleccion(item.id)
    setError(null)
    try {
      const baseUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
      const respuesta = await fetch(`${baseUrl}/api/v1/mapeocolumnas/seleccion`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...headersAuth() },
        body: JSON.stringify({ grillas, seleccion }),
      })
      const datos = await respuesta.json().catch(() => ({}))
      if (!respuesta.ok) throw new Error(datos.detail || `Error HTTP ${respuesta.status}`)
      setSeleccionValidada(actual => ({ ...actual, [item.id]: datos }))
    } catch (err) {
      setError('No se pudo validar la selección: ' + err.message)
    } finally {
      setValidandoSeleccion(null)
    }
  }

  async function handleProcesar(item) {
    setProcesando(item.id)
    setError(null)
    try {
      // Los endpoints de la API están montados bajo /api/v1.
      const baseUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
      const respuesta = await fetch(`${baseUrl}/api/v1/documentos/${encodeURIComponent(item.id)}/procesar`, {
        method: 'POST',
        headers: { ...headersAuth() },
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
      <div className="nx-btnrow nx-page-actions">
        <button type="button" className="nx-btn primary" onClick={onNuevo}>+ Nuevo documento</button>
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
          <h2>Documentos</h2>
        </div>
        {cargando ? (
          <div className="nx-loading" role="status" aria-live="polite">Cargando documentos…</div>
        ) : items.length === 0 ? (
          <div className="nx-empty"><strong>No hay documentos todavía</strong><p style={{ marginTop: 6 }}>Cargá un PDF para empezar a consultar sus grillas.</p></div>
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
                <>
                  <tr key={item.id}>
                    <td>{item.nombre}</td>
                    <td>{item.nombre_archivo}</td>
                    <td>
                      <div className="nx-acciones">
                        <button
                          className="nx-btn sm"
                          onClick={() => handleVerGrillas(item)}
                          disabled={consultandoGrillas !== null}
                        >
                          {consultandoGrillas === item.id ? 'Consultando...' : 'Consultar grillas antes de procesar'}
                        </button>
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
                  {Object.prototype.hasOwnProperty.call(grillasPorDocumento, item.id) && (
                    <tr key={`${item.id}-grillas`}>
                      <td colSpan="3">
                        <div className="nx-card-body" aria-live="polite">
                          <strong>Grillas detectadas</strong>
                          {consultandoGrillas === item.id && <p role="status">Buscando grillas...</p>}
                          {grillasPorDocumento[item.id].length === 0 ? (
                            <p>No se detectaron grillas en el documento.</p>
                          ) : (
                            <>
                              <nav className="nx-nav" role="tablist" aria-orientation="horizontal" aria-label={`Grillas detectadas en ${item.nombre || item.nombre_archivo}`}>
                                {grillasPorDocumento[item.id].map((grilla, indice) => {
                                  const indiceGrilla = grilla.indice ?? indice
                                  const activa = (grillaActivaPorDocumento[item.id] ?? grillasPorDocumento[item.id][0]?.indice ?? 0) === indiceGrilla
                                  return (
                                    <button
                                      key={indiceGrilla}
                                      id={`grilla-tab-${item.id}-${indiceGrilla}`}
                                      type="button"
                                      role="tab"
                                      aria-label={`Mostrar vista previa de la grilla ${indice + 1}`}
                                      aria-controls={`grilla-panel-${item.id}-${indiceGrilla}`}
                                      aria-selected={activa}
                                      tabIndex={activa ? 0 : -1}
                                      className={`nx-tab${activa ? ' on' : ''}`}
                                      onClick={() => setGrillaActivaPorDocumento(actual => ({ ...actual, [item.id]: indiceGrilla }))}
                                      onKeyDown={evento => {
                                        if (evento.key !== 'ArrowRight' && evento.key !== 'ArrowLeft') return
                                        evento.preventDefault()
                                        const direccion = evento.key === 'ArrowRight' ? 1 : -1
                                        const siguiente = (indice + direccion + grillasPorDocumento[item.id].length) % grillasPorDocumento[item.id].length
                                        const grillaSiguiente = grillasPorDocumento[item.id][siguiente]
                                        setGrillaActivaPorDocumento(actual => ({ ...actual, [item.id]: grillaSiguiente.indice ?? siguiente }))
                                        document.getElementById(`grilla-tab-${item.id}-${grillaSiguiente.indice ?? siguiente}`)?.focus()
                                      }}
                                    >
                                      Grilla {indice + 1}
                                    </button>
                                  )
                                })}
                              </nav>
                              {grillasPorDocumento[item.id]
                                .filter((grilla, indice) => (grilla.indice ?? indice) === (grillaActivaPorDocumento[item.id] ?? (grillasPorDocumento[item.id][0]?.indice ?? 0)))
                                .map((grilla, indice) => (
                            <div key={grilla.indice ?? indice} id={`grilla-panel-${item.id}-${grilla.indice ?? indice}`} role="tabpanel" aria-labelledby={`grilla-tab-${item.id}-${grilla.indice ?? indice}`} tabIndex={0} style={{ marginTop: 10 }}>
                              <strong>Índice de grilla {grilla.indice} — Columnas detectadas</strong>
                              <p role="status" aria-live="polite">
                                {(selecciones[item.id] || []).filter(clave => clave.startsWith(`${grilla.indice}:`)).length > 0
                                  ? `${(selecciones[item.id] || []).filter(clave => clave.startsWith(`${grilla.indice}:`)).length} columna(s) seleccionada(s) en esta grilla.`
                                  : 'No hay columnas seleccionadas en esta grilla.'}
                              </p>
                              <div className="nx-field">
                                <label>
                                  <input
                                    type="checkbox"
                                    checked={Math.max(grilla.columnas?.length || 0, grilla.encabezados?.length || 0) > 0 && Array.from({ length: Math.max(grilla.columnas?.length || 0, grilla.encabezados?.length || 0) }, (_, indice) => (selecciones[item.id] || []).includes(`${grilla.indice}:${indice}`)).every(Boolean)}
                                    onChange={e => {
                                      const columnas = grilla.columnas || grilla.encabezados || []
                                      columnas.forEach((_, indice) => cambiarSeleccion(item.id, grilla.indice, indice, e.target.checked))
                                    }}
                                  />{' '}
                                  Seleccionar todas las columnas de esta grilla
                                </label>
                              </div>
                              {Math.max(grilla.columnas?.length || 0, grilla.encabezados?.length || 0) === 0 ? (
                                <p>No se detectaron columnas en esta grilla.</p>
                              ) : (
                                <ol>
                                  {Array.from({ length: Math.max(grilla.columnas?.length || 0, grilla.encabezados?.length || 0) }, (_, indice) => {
                                    const textoEncabezado = valor => {
                                      if (typeof valor === 'string') return valor.trim()
                                      if (valor && typeof valor === 'object') {
                                        const texto = valor.encabezado ?? valor.header ?? valor.nombre
                                          ?? valor.texto ?? valor.titulo ?? valor.label ?? valor.valor
                                        return texto == null ? '' : String(texto).trim()
                                      }
                                      return ''
                                    }
                                    const encabezado = textoEncabezado(grilla.encabezados?.[indice])
                                      || textoEncabezado(grilla.columnas?.[indice])
                                    return (
                                      <li key={indice}>
                                        <label>
                                          <input
                                            type="checkbox"
                                            checked={(selecciones[item.id] || []).includes(`${grilla.indice}:${indice}`)}
                                            onChange={e => cambiarSeleccion(item.id, grilla.indice, indice, e.target.checked)}
                                          />{' '}
                                          {encabezado || '(sin encabezado)'}
                                        </label>
                                      </li>
                                    )
                                  })}
                                </ol>
                              )}
                              {grilla.filas?.length > 0 && (
                                <div style={{ overflowX: 'auto', marginTop: 8 }}>
                                  <strong>Vista previa de la grilla ({grilla.filas.length} filas de muestra)</strong>
                                  <table className="nx-table" aria-label={`Vista previa de la grilla ${grilla.indice + 1}`}>
                                    {grilla.encabezados?.length > 0 && (
                                      <thead>
                                        <tr>
                                          {grilla.encabezados.map((encabezado, indiceColumna) => (
                                            <th key={indiceColumna} scope="col">
                                              {encabezado || `Columna ${indiceColumna + 1}`}
                                            </th>
                                          ))}
                                        </tr>
                                      </thead>
                                    )}
                                    <tbody>
                                      {grilla.filas.map((fila, indiceFila) => (
                                        <tr key={indiceFila}>
                                          {(Array.isArray(fila) ? fila : []).map((celda, indiceCelda) => (
                                            <td key={indiceCelda}>{celda || ''}</td>
                                          ))}
                                        </tr>
                                      ))}
                                    </tbody>
                                  </table>
                                </div>
                              )}
                            </div>
                                ))}
                            </>
                          )}
                          <div className="nx-btnrow">
                            <button
                              type="button"
                              className="nx-btn primary"
                              onClick={() => handleValidarSeleccion(item)}
                              disabled={validandoSeleccion !== null || !(selecciones[item.id] || []).length}
                            >
                              {validandoSeleccion === item.id ? 'Validando...' : 'Validar columnas seleccionadas'}
                            </button>
                            <button
                              type="button"
                              className="nx-btn"
                              onClick={() => {
                                const clave = (selecciones[item.id] || [])[0]
                                const guardadas = seleccionValidada[item.id]
                                if (!clave || !Array.isArray(guardadas)) return
                                const [indice_grilla_pdf, indiceColumna] = clave.split(':').map(Number)
                                const mapeoGuardado = guardadas.find(mapeo =>
                                  mapeo.indice_grilla_pdf === indice_grilla_pdf && mapeo.columna === indiceColumna
                                )
                                if (mapeoGuardado) onMapearColumna?.(mapeoGuardado)
                              }}
                              disabled={
                                !(selecciones[item.id] || []).length
                                || !Array.isArray(seleccionValidada[item.id])
                              }
                            >
                              Configurar mapeo guardado de la primera columna seleccionada
                            </button>
                          </div>
                          <p aria-live="polite">
                            Columnas seleccionadas: {(selecciones[item.id] || []).length}
                          </p>
                          {seleccionValidada[item.id] && (
                            <div role="status" aria-live="polite">
                              {seleccionValidada[item.id].length === 0 ? (
                                'La validación no devolvió columnas seleccionadas.'
                              ) : (
                                <>
                                  Selección guardada como mapeos reutilizables ({seleccionValidada[item.id].length} columnas):{' '}
                                  {seleccionValidada[item.id].map(columna =>
                                    `Grilla ${columna.indice_grilla_pdf}, columna ${columna.columna + 1}: ${columna.encabezado || '(sin encabezado)'}`
                                  ).join(' · ')}
                                </>
                              )}
                            </div>
                          )}
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
