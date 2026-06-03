import { Link } from 'react-router-dom'

const DIFFICULTY_LABEL = {
  easy: { label: 'Fácil', color: 'text-green-600 bg-green-50' },
  medium: { label: 'Media', color: 'text-yellow-600 bg-yellow-50' },
  hard: { label: 'Difícil', color: 'text-orange-600 bg-orange-50' },
  expert: { label: 'Experto', color: 'text-red-600 bg-red-50' },
}

export default function RouteCard({ route }) {
  const diff = DIFFICULTY_LABEL[route.difficulty] || DIFFICULTY_LABEL.medium

  return (
    <Link to={`/routes/${route.id}`} className="block bg-white rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition overflow-hidden">
      {route.cover_image ? (
        <img src={route.cover_image} alt={route.title} className="w-full h-40 object-cover" />
      ) : (
        <div className="w-full h-40 bg-gradient-to-br from-brand-100 to-brand-50 flex items-center justify-center text-4xl">
          🗺️
        </div>
      )}

      <div className="p-4">
        <div className="flex items-start justify-between gap-2 mb-2">
          <h3 className="font-semibold text-gray-900 leading-tight">{route.title}</h3>
          <span className={`text-xs font-medium px-2 py-0.5 rounded-full shrink-0 ${diff.color}`}>
            {diff.label}
          </span>
        </div>

        <p className="text-sm text-gray-500 mb-3">
          por {route.author?.username || 'Anónimo'}
        </p>

        <div className="flex gap-4 text-sm text-gray-600">
          <span title="Distancia">📏 {route.distance_km} km</span>
          <span title="Desnivel">⛰️ {route.elevation_gain_m} m</span>
          <span title="Likes">❤️ {route.likes_count}</span>
        </div>
      </div>
    </Link>
  )
}
