export default function ArchivoUpload({ archivo, onSeleccionar, deshabilitado = false }) {
  function handleChange(event) {
    onSeleccionar?.(event.target.files?.[0] || null)
    // Permite volver a seleccionar el mismo archivo después de quitarlo.
    event.target.value = ''
  }

  return (
    <div className="nx-field">
      <label htmlFor="archivo">Archivo PDF</label>
      <input
        id="archivo"
        type="file"
        accept=".pdf,application/pdf"
        disabled={deshabilitado}
        onChange={handleChange}
      />
      {archivo && (
        <div role="status">Archivo seleccionado: {archivo.name}</div>
      )}
    </div>
  )
}
