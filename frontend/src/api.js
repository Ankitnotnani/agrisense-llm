const API_BASE = import.meta.env.VITE_API_URL || '/api'

export async function getHealth() {
  const r = await fetch(`${API_BASE}/health`)
  if (!r.ok) throw new Error('Backend not reachable')
  return r.json()
}

export async function getAdvisory(payload) {
  const r = await fetch(`${API_BASE}/advisory`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!r.ok) {
    let detail = `Request failed (${r.status})`
    try {
      const j = await r.json()
      if (j.detail) detail = typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail)
    } catch (_) {}
    throw new Error(detail)
  }
  return r.json()
}
