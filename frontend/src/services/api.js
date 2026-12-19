const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export async function apiGet(path, { signal } = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
    signal,
  })

  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const body = await response.json()
      detail = body.detail || detail
    } catch {
      // Keep the HTTP status message when the response is not JSON.
    }
    throw new Error(detail)
  }

  return response.json()
}
