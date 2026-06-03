import client from './client'

export const getRoutes = (params) => client.get('/routes/', { params }).then(r => r.data)
export const getRoute = (id) => client.get(`/routes/${id}/`).then(r => r.data)
export const createRoute = (formData) => client.post('/routes/create/', formData, {
  headers: { 'Content-Type': 'multipart/form-data' },
}).then(r => r.data)
export const getMyRoutes = () => client.get('/routes/my/').then(r => r.data)
export const downloadRoute = (id) => window.open(`/api/routes/${id}/download/`, '_blank')
export const toggleLike = (id) => client.post(`/routes/${id}/like/`).then(r => r.data)
export const getComments = (id) => client.get(`/routes/${id}/comments/`).then(r => r.data)
export const addComment = (id, body) => client.post(`/routes/${id}/comments/`, { body }).then(r => r.data)
