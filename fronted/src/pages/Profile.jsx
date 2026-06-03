import { useQuery } from '@tanstack/react-query'
import { getMyRoutes } from '../api/routes'
import { useAuth } from '../context/AuthContext'
import RouteCard from '../components/RouteCard'

export default function Profile() {
  const { user } = useAuth()
  const { data: routes = [], isLoading } = useQuery({
    queryKey: ['my-routes'],
    queryFn: getMyRoutes,
  })

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-8 mb-8 flex items-center gap-6">
        <div className="w-20 h-20 rounded-full bg-brand-100 flex items-center justify-center text-3xl font-bold text-brand-700">
          {user?.username?.[0]?.toUpperCase()}
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{user?.username}</h1>
          <p className="text-gray-500 text-sm">{user?.email}</p>
        </div>
      </div>

      <h2 className="text-xl font-semibold text-gray-900 mb-4">Mis rutas ({routes.length})</h2>

      {isLoading && <div className="text-gray-400">Cargando...</div>}

      {!isLoading && routes.length === 0 && (
        <div className="text-center py-16">
          <p className="text-4xl mb-3">🗺️</p>
          <p className="text-gray-500">Aún no has subido ninguna ruta.</p>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {routes.map(route => <RouteCard key={route.id} route={route} />)}
      </div>
    </div>
  )
}
