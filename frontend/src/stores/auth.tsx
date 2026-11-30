import React, { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { fetchCurrentUser, login as loginRequest, type CurrentUser } from '@/api/auth'

interface AuthState {
  user: CurrentUser | null
  token: string | null
  loading: boolean
  login: (username: string, password: string, useLdap?: boolean) => Promise<void>
  logout: () => void
  can: (code: string) => boolean
}

const AuthContext = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<CurrentUser | null>(null)
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('omega_token'))
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!token) {
      setLoading(false)
      return
    }
    fetchCurrentUser()
      .then(setUser)
      .catch((error) => console.error('恢复登录态失败', error))
      .finally(() => setLoading(false))
  }, [token])

  const value = useMemo<AuthState>(
    () => ({
      user,
      token,
      loading,
      login: async (username, password, useLdap = false) => {
        const response = await loginRequest(username, password, useLdap)
        localStorage.setItem('omega_token', response.access_token)
        setToken(response.access_token)
        setUser(response.user)
      },
      logout: () => {
        localStorage.removeItem('omega_token')
        setToken(null)
        setUser(null)
      },
      can: (code: string) => Boolean(user?.permissions.includes(code)),
    }),
    [user, token, loading],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth 必须在 AuthProvider 内使用')
  return context
}
