import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createRoute } from '../api/routes'

const DIFFICULTIES = [
  { value: 'easy', label: 'Fácil' },
  { value: 'medium', label: 'Media' },
  { value: 'hard', label: 'Difícil' },
  { value: 'expert', label: 'Experto' },
]

export default function Upload() {
  const [form, setForm] = useState({ title: '', description: '', difficulty: 'medium', is_public: true })
  const [gpxFile, setGpxFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const set = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!gpxFile) { setError('Selecciona un archivo GPX'); return }
    setError('')
    setLoading(true)
    try {
      const fd = new FormData()
      Object.entries(form).forEach(([k, v]) => fd.append(k, v))
      fd.append('gpx_file', gpxFile)
      const route = await createRoute(fd)
      navigate(`/routes/${route.id}`)
    } catch (err) {
      const msg = err.response?.data
      setError(typeof msg === 'object' ? Object.values(msg).flat().join(' ') : 'Error al subir la ruta')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Subir nueva ruta</h1>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-8 space-y-5">
        {error && <div className="bg-red-50 text-red-600 text-sm px-4 py-3 rounded-lg">{error}</div>}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Archivo GPX *</label>
          <input type="file" accept=".gpx" required onChange={e => setGpxFile(e.target.files[0])}
            className="w-full text-sm text-gray-500 file:mr-3 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-brand-50 file:text-brand-700 file:font-medium hover:file:bg-brand-100" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Título *</label>
          <input type="text" required value={form.title} onChange={set('title')}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            placeholder="ej. Vuelta por la Sierra Norte" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Descripción</label>
          <textarea rows={3} value={form.description} onChange={set('description')}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 resize-none"
            placeholder="Describe la ruta, puntos de interés, firme..." />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Dificultad</label>
          <select value={form.difficulty} onChange={set('difficulty')}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500">
            {DIFFICULTIES.map(d => <option key={d.value} value={d.value}>{d.label}</option>)}
          </select>
        </div>

        <div className="flex items-center gap-2">
          <input type="checkbox" id="public" checked={form.is_public}
            onChange={e => setForm(f => ({ ...f, is_public: e.target.checked }))}
            className="rounded border-gray-300 text-brand-600 focus:ring-brand-500" />
          <label htmlFor="public" className="text-sm text-gray-700">Ruta pública (visible para todos)</label>
        </div>

        <button type="submit" disabled={loading}
          className="w-full bg-brand-600 text-white py-2.5 rounded-lg font-medium hover:bg-brand-700 transition disabled:opacity-50">
          {loading ? 'Subiendo ruta...' : 'Subir ruta'}
        </button>
      </form>
    </div>
  )
}
