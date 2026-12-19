
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

async function apiRequest(path, { method = 'GET', body, signal } = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: {
      Accept: 'application/json',
      ...(body !== undefined && { 'Content-Type': 'application/json' }),
    },
    ...(body !== undefined && { body: JSON.stringify(body) }),
    signal,
  })

  if (!response.ok) {
    let detail = `Request failed (${response.status})`

    try {
      const result = await response.json()
      detail = result.detail || detail
    } catch {
      // Keep the HTTP status message.
    }

    throw new Error(detail)
  }

  if (response.status === 204) return null

  return response.json()
}

export function apiGet(path, options = {}) {
  return apiRequest(path, options)
}

export function apiPost(path, body) {
  return apiRequest(path, { method: 'POST', body })
}

export function apiPatch(path, body) {
  return apiRequest(path, { method: 'PATCH', body })
}
