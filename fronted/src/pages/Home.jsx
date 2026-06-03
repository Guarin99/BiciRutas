import { useQuery } from '@tanstack/react-query'
import { getRoutes } from '../api/routes'
import RouteCard from '../components/RouteCard'

export default function Home() {
  const { data: routes = [], isLoading, error } = useQuery({
    queryKey: ['routes'],
    queryFn: () => getRoutes(),
  })

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Descubre rutas</h1>
        <p className="text-gray-500">Explora rutas de ciclismo compartidas por la comunidad</p>
      </div>

      {isLoading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="bg-white rounded-xl border border-gray-100 h-64 animate-pulse" />
          ))}
        </div>
      )}

      {error && (
        <div className="text-center py-16 text-red-500">
          Error al cargar las rutas. ¿Está el backend activo?
        </div>
      )}

      {!isLoading && routes.length === 0 && (
        <div className="text-center py-16">
          <p className="text-5xl mb-4">🗺️</p>
          <p className="text-gray-500 text-lg">Aún no hay rutas. ¡Sube la primera!</p>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {routes.map(route => (
          <RouteCard key={route.id} route={route} />
        ))}
      </div>
    </div>
  )
}
