import { useState, useRef, useEffect } from 'react'
import { login } from '../api/sesion'

export default function Login({ onEntrar }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [entrando, setEntrando] = useState(false)
  const emailRef = useRef(null)

  useEffect(() => { emailRef.current?.focus() }, [])

  async function entrar() {
    if (entrando || !email.trim() || !password) return
    setEntrando(true)
    setError('')
    try {
      const usuario = await login(email.trim(), password)
      onEntrar(usuario)
    } catch (err) {
      setError(err.message)
    } finally {
      setEntrando(false)
    }
  }

  const listo = email.trim() && password && !entrando

  return (
    <div style={{
      minHeight: '100vh', display: 'grid', placeItems: 'center',
      background: '#eef2f7',
      fontFamily: "system-ui, -apple-system, 'Segoe UI', sans-serif",
    }}>
      <div style={{
        width: 360, maxWidth: '90vw', background: '#fff',
        borderRadius: 12, padding: 32,
        boxShadow: '0 4px 24px rgba(0,0,0,.08)',
      }}>
        <h1 style={{ fontSize: 22, margin: 0, color: '#1a202c' }}>Iniciar sesión</h1>
        <p style={{ fontSize: 13, color: '#718096', margin: '6px 0 24px' }}>
          Sistema generado por Nuxflow
        </p>

        {error && (
          <div style={{
            background: '#fff5f5', border: '1px solid #feb2b2', borderRadius: 8,
            padding: '10px 12px', fontSize: 13, color: '#c53030', marginBottom: 16,
          }}>
            {error}
          </div>
        )}

        <label style={etiqueta}>Email</label>
        <input
          ref={emailRef}
          type="email"
          value={email}
          onChange={e => setEmail(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') entrar() }}
          autoComplete="username"
          style={campo}
        />

        <label style={etiqueta}>Contraseña</label>
        <input
          type="password"
          value={password}
          onChange={e => setPassword(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') entrar() }}
          autoComplete="current-password"
          style={{ ...campo, marginBottom: 22 }}
        />

        <button
          onClick={entrar}
          disabled={!listo}
          style={{
            width: '100%', padding: '11px 0', borderRadius: 8, border: 'none',
            background: listo ? '#2b6cb0' : '#cbd5e0',
            color: '#fff', fontSize: 14, fontWeight: 600,
            cursor: listo ? 'pointer' : 'not-allowed',
          }}
        >
          {entrando ? 'Entrando...' : 'Entrar'}
        </button>

        <p style={{ fontSize: 12, color: '#a0aec0', marginTop: 18, lineHeight: 1.5 }}>
          Las credenciales del administrador están en el archivo <code>.env</code>
          del backend, en <code>ADMIN_EMAIL</code> y <code>ADMIN_PASSWORD</code>.
        </p>
      </div>
    </div>
  )
}

const campo = {
  width: '100%', padding: '10px 12px', borderRadius: 8,
  border: '1px solid #cbd5e0', fontSize: 14, marginBottom: 14,
  boxSizing: 'border-box', fontFamily: 'inherit',
}

const etiqueta = {
  display: 'block', fontSize: 12, fontWeight: 600, color: '#4a5568',
  marginBottom: 6, textTransform: 'uppercase', letterSpacing: '.03em',
}