import { Navigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function ProtectedRoute({ children }) {
  const { authenticated, initializing } = useAuth()

  if (initializing) return null
  if (!authenticated) return <Navigate to="/login" replace />

  return children
}
