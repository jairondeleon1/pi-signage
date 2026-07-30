const API_BASE = "/api/portal"
const TOKEN_KEY = "signage_portal_token"

let unauthorizedHandler: (() => void) | null = null

export function onUnauthorized(handler: () => void) {
  unauthorizedHandler = handler
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

export class ApiError extends Error {
  status: number
  body: unknown

  constructor(status: number, body: unknown) {
    super(`API error ${status}`)
    this.status = status
    this.body = body
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken()
  const headers = new Headers(options.headers)
  if (token) headers.set("Authorization", `Token ${token}`)
  if (options.body && !(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json")
  }

  const resp = await fetch(`${API_BASE}${path}`, { ...options, headers })

  if (resp.status === 401) {
    unauthorizedHandler?.()
    throw new ApiError(401, null)
  }

  if (!resp.ok) {
    const body = await resp.json().catch(() => null)
    throw new ApiError(resp.status, body)
  }

  if (resp.status === 204) return undefined as T
  return (await resp.json()) as T
}

function toBody(data: unknown): BodyInit | undefined {
  if (data === undefined) return undefined
  return data instanceof FormData ? data : JSON.stringify(data)
}

export const api = {
  get: <T,>(path: string) => request<T>(path),
  post: <T,>(path: string, data?: unknown) => request<T>(path, { method: "POST", body: toBody(data) }),
  patch: <T,>(path: string, data?: unknown) => request<T>(path, { method: "PATCH", body: toBody(data) }),
  delete: (path: string) => request<void>(path, { method: "DELETE" }),
}

export async function login(username: string, password: string): Promise<string> {
  const resp = await fetch(`${API_BASE}/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  })
  if (!resp.ok) {
    throw new ApiError(resp.status, await resp.json().catch(() => null))
  }
  const data = (await resp.json()) as { token: string }
  return data.token
}
