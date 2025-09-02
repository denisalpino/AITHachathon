import React, { useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export default function App() {
  const [a, setA] = useState('')
  const [b, setB] = useState('')
  const [op, setOp] = useState('+')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function onCalc(e) {
    e.preventDefault()
    setError(null)
    setResult(null)

    const payload = { a: Number(a), b: Number(b), op }

    if (Number.isNaN(payload.a) || Number.isNaN(payload.b)) {
      setError('Please enter valid numbers')
      return
    }

    try {
      const res = await fetch(`${API_BASE_URL}/api/calc`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })

      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data?.detail || `HTTP ${res.status}`)
      }

      const data = await res.json()
      setResult(`${data.expression} = ${data.result}`)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div style={{ maxWidth: 520, margin: '3rem auto', fontFamily: 'ui-sans-serif, system-ui' }}>
      <h1>🧮 Calculator</h1>
      <form onSubmit={onCalc} style={{ display: 'grid', gap: 12 }}>
        <input
          value={a}
          onChange={(e) => setA(e.target.value)}
          placeholder="First number"
          inputMode="decimal"
        />
        <select value={op} onChange={(e) => setOp(e.target.value)}>
          <option value="+">+</option>
          <option value="-">-</option>
          <option value="*">*</option>
          <option value="/">/</option>
        </select>
        <input
          value={b}
          onChange={(e) => setB(e.target.value)}
          placeholder="Second number"
          inputMode="decimal"
        />
        <button type="submit">Calculate</button>
      </form>
      {result && <p style={{ marginTop: 16 }}>Result: <strong>{result}</strong></p>}
      {error && <p style={{ marginTop: 16, color: 'crimson' }}>Error: {error}</p>}
      <hr style={{ margin: '2rem 0' }} />
      <details>
        <summary>Health check</summary>
        <code>GET {API_BASE_URL}/health</code>
      </details>
    </div>
  )
}
