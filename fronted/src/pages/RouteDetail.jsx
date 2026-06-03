import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getRoute, toggleLike, downloadRoute, getComments, addComment } from '../api/routes'
import client from '../api/client'
import { useAuth } from '../context/AuthContext'
import MapView from '../components/MapView'
import { useState } from 'react'

export default function RouteDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const [comment, setComment] = useState('')

  const { data: route, isLoading } = useQuery({
    queryKey: ['route', id],
    queryFn: () => getRoute(id),
  })

  const { data: comments = [] } = useQuery({
    queryKey: ['comments', id],
    queryFn: () => getComments(id),
  })

  const likeMutation = useMutation({
    mutationFn: () => toggleLike(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['route', id] }),
  })

  const deleteMutation = useMutation({
    mutationFn: () => client.delete(`/routes/${id}/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['routes'] })
      queryClient.invalidateQueries({ queryKey: ['my-routes'] })
      navigate('/')
    },
  })

  const commentMutation = useMutation({
    mutationFn: () => addComment(id, comment),
    onSuccess: () => {
      setComment('')
      queryClient.invalidateQueries({ queryKey: ['comments', id] })
    },
  })

  if (isLoading) return <div className="flex items-center justify-center h-64 text-gray-400">Cargando ruta...</div>
  if (!route) return <div className="text-center py-16 text-gray-400">Ruta no encontrada</div>

  const isOwner = user && route.author?.id === user.pk

  const handleDelete = () => {
    if (confirm('¿Eliminar esta ruta? Esta acción no se puede deshacer.')) {
      deleteMutation.mutate()
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-1">{route.title}</h1>
          <p className="text-gray-500 text-sm">por {route.author?.username} · {new Date(route.created_at).toLocaleDateString('es-ES')}</p>
        </div>
        {isOwner && (
          <button
            onClick={handleDelete}
            disabled={deleteMutation.isPending}
            className="text-sm text-red-500 border border-red-200 px-3 py-1.5 rounded-lg hover:bg-red-50 transition disabled:opacity-50"
          >
            Eliminar ruta
          </button>
        )}
      </div>

      <div className="mb-6">
        <MapView coordinates={route.coordinates} />
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
        {[
          { icon: '📏', label: 'Distancia', value: `${route.distance_km} km` },
          { icon: '⛰️', label: 'Desnivel +', value: `${route.elevation_gain_m} m` },
          { icon: '⬇️', label: 'Desnivel -', value: `${route.elevation_loss_m} m` },
          { icon: '🏔️', label: 'Altitud máx.', value: `${route.max_elevation_m} m` },
        ].map(({ icon, label, value }) => (
          <div key={label} className="bg-white rounded-xl border border-gray-100 p-4 text-center">
            <div className="text-2xl mb-1">{icon}</div>
            <div className="text-xs text-gray-500 mb-0.5">{label}</div>
            <div className="font-semibold text-gray-900">{value}</div>
          </div>
        ))}
      </div>

      {route.description && (
        <div className="bg-white rounded-xl border border-gray-100 p-6 mb-6">
          <h2 className="font-semibold text-gray-900 mb-2">Descripción</h2>
          <p className="text-gray-600 text-sm leading-relaxed">{route.description}</p>
        </div>
      )}

      <div className="flex gap-3 mb-8">
        <button
          onClick={() => downloadRoute(id)}
          className="flex items-center gap-2 bg-brand-600 text-white px-5 py-2.5 rounded-lg font-medium hover:bg-brand-700 transition text-sm"
        >
          ⬇️ Descargar GPX
        </button>
        {user && !isOwner && (
          <button
            onClick={() => likeMutation.mutate()}
            className="flex items-center gap-2 border border-gray-200 px-5 py-2.5 rounded-lg font-medium hover:bg-gray-50 transition text-sm"
          >
            ❤️ {route.likes_count}
          </button>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-6">
        <h2 className="font-semibold text-gray-900 mb-4">Comentarios ({comments.length})</h2>

        {user && (
          <form onSubmit={(e) => { e.preventDefault(); commentMutation.mutate() }} className="mb-6 flex gap-2">
            <input
              value={comment} onChange={e => setComment(e.target.value)}
              placeholder="Escribe un comentario..."
              className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
            <button type="submit" disabled={!comment || commentMutation.isPending}
              className="bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition disabled:opacity-50">
              Enviar
            </button>
          </form>
        )}

        <div className="space-y-4">
          {comments.map(c => (
            <div key={c.id} className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-brand-100 flex items-center justify-center text-sm font-semibold text-brand-700 shrink-0">
                {c.user?.username?.[0]?.toUpperCase()}
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">{c.user?.username}</p>
                <p className="text-sm text-gray-600">{c.body}</p>
              </div>
            </div>
          ))}
          {comments.length === 0 && <p className="text-sm text-gray-400">Sin comentarios aún.</p>}
        </div>
      </div>
    </div>
  )
}
