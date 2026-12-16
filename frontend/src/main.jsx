import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'

const rootElement = document.getElementById('root')

if (rootElement) {
  document.documentElement.lang = 'es'
  document.title = 'PDF a Excel | Gestión de documentos'
}

// Elimina de la interfaz el subtexto de atribución, incluso si se vuelve a
// renderizar el componente que lo contiene.
const observador = new MutationObserver(() => {
  rootElement.querySelectorAll('*').forEach(elemento => {
    if (
      elemento.textContent.trim() === 'Sistema generado por Nuxflow' &&
      !Array.from(elemento.children).some(hijo => hijo.textContent.trim() === 'Sistema generado por Nuxflow')
    ) {
      elemento.remove()
    }
  })
})
observador.observe(rootElement, { childList: true, subtree: true })

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
