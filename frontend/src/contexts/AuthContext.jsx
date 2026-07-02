import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { getAuthToken } from '../services/apiClient'
import { clearAuthSession, getCurrentUser, login, readStoredUser, storeAuthUser } from '../services/authService'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [profile, setProfile] = useState(readStoredUser)
  const [authenticated, setAuthenticated] = useState(Boolean(getAuthToken()))
  const [initializing, setInitializing] = useState(true)

  const logout = useCallback(() => {
    clearAuthSession()
    setProfile(null)
    setAuthenticated(false)
  }, [])

  const refreshCurrentUser = useCallback(async () => {
    const currentUser = await getCurrentUser()
    const nextProfile = buildProfile(currentUser)

    storeAuthUser(nextProfile)
    setProfile(nextProfile)
    setAuthenticated(true)

    return nextProfile
  }, [])

  const signIn = useCallback(async credentials => {
    await login(credentials)
    return refreshCurrentUser()
  }, [refreshCurrentUser])

  useEffect(() => {
    let active = true

    async function restoreSession() {
      if (!getAuthToken()) {
        if (active) {
          setAuthenticated(false)
          setInitializing(false)
        }
        return
      }

      try {
        await refreshCurrentUser()
      } catch {
        if (active) logout()
      } finally {
        if (active) setInitializing(false)
      }
    }

    restoreSession()

    function handleUnauthorized() {
      logout()
    }

    window.addEventListener('bsc:unauthorized', handleUnauthorized)

    return () => {
      active = false
      window.removeEventListener('bsc:unauthorized', handleUnauthorized)
    }
  }, [logout, refreshCurrentUser])

  const value = useMemo(() => ({
    authenticated,
    initializing,
    profile,
    login: signIn,
    logout,
    refreshCurrentUser,
  }), [authenticated, initializing, logout, profile, refreshCurrentUser, signIn])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth debe usarse dentro de AuthProvider')
  }
  return context
}

function buildProfile(user) {
  const initials = user.name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map(part => part[0])
    .join('')
    .toUpperCase()

  const titlesByRole = {
    QUALITY: 'Calidad',
    LEADER: 'Líder de Área',
    MANAGEMENT: 'Gerencia General',
  }

  return {
    id: user.id,
    area_id: user.area_id,
    email: user.email,
    backendRole: user.role,
    role: user.role === 'LEADER' ? 'leader' : 'manager',
    name: user.name,
    title: titlesByRole[user.role] || 'Usuario BSC',
    initials: initials || 'US',
  }
}
