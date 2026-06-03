import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { logout } from '../api/auth'

export default function Navbar() {
  const { user, logoutUser } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout().catch(() => {})
    logoutUser()
    navigate('/')
  }

  return (
    <nav className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 text-brand-600 font-bold text-xl">
          <span>🚴</span>
          <span>Offroad La Manchuela</span>
        </Link>

        <div className="flex items-center gap-4">
          <Link to="/" className="text-gray-600 hover:text-brand-600 text-sm font-medium">
            Explorar
          </Link>

          {user ? (
            <>
              <Link to="/upload" className="bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition">
                + Subir ruta
              </Link>
              <Link to="/profile" className="text-gray-600 hover:text-brand-600 text-sm font-medium">
                Mi perfil
              </Link>
              <button onClick={handleLogout} className="text-gray-400 hover:text-red-500 text-sm">
                Salir
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-gray-600 hover:text-brand-600 text-sm font-medium">
                Entrar
              </Link>
              <Link to="/register" className="bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition">
                Registrarse
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}
