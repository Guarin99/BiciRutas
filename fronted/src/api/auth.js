import client from './client'

export const login = (email, password) =>
  client.post('/auth/login/', { email, password }).then(r => r.data)

export const register = (email, password1, password2) =>
  client.post('/auth/registration/', { email, password1, password2 }).then(r => r.data)

export const logout = () => client.post('/auth/logout/')

export const getMe = () => client.get('/users/me/').then(r => r.data)
