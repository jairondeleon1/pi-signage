import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react"
import { getToken, login as apiLogin, onUnauthorized, setToken as persistToken } from "../lib/api"

interface AuthContextValue {
  token: string | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setTokenState] = useState<string | null>(() => getToken())

  useEffect(() => {
    onUnauthorized(() => {
      persistToken(null)
      setTokenState(null)
    })
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      token,
      isAuthenticated: Boolean(token),
      login: async (username, password) => {
        const newToken = await apiLogin(username, password)
        persistToken(newToken)
        setTokenState(newToken)
      },
      logout: () => {
        persistToken(null)
        setTokenState(null)
      },
    }),
    [token],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within AuthProvider")
  return ctx
}
