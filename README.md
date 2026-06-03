# Offroad La Manchuela

Plataforma de rutas ciclistas para La Manchuela de Cuenca. Sube, descubre y descarga tracks GPX. Una mezcla entre Wikiloc y Strava.

## Stack

| Capa | Tecnología |
|------|-----------|
| Backend | Python · Django · Django REST Framework · GeoDjango |
| Base de datos | PostgreSQL + PostGIS |
| Frontend Web | React + Vite |
| Mobile | React Native |
| Auth | Email · Google · Strava · Apple (django-allauth) |
| Infraestructura | Docker + Docker Compose |

## Estructura del proyecto

```
offroad-la-manchuela/
├── backend/
│   ├── apps/
│   │   ├── users/       # Perfiles y autenticación
│   │   └── routes/      # Rutas, GPX, likes, comentarios
│   ├── config/          # Settings, URLs, WSGI
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── fronted/             # React + Vite
├── docker-compose.yml
└── media/               # Archivos subidos (GPX, imágenes)
```

## API Endpoints

### Auth
| Método | URL | Descripción |
|--------|-----|-------------|
| POST | `/api/auth/login/` | Login con email |
| POST | `/api/auth/registration/` | Registro con email |
| POST | `/api/auth/logout/` | Logout |
| POST | `/api/auth/token/refresh/` | Renovar JWT |
| GET/POST | `/api/auth/social/` | Login social (Google, Strava, Apple) |

### Usuarios
| Método | URL | Descripción |
|--------|-----|-------------|
| GET/PUT | `/api/users/me/` | Perfil propio |
| PATCH | `/api/users/me/profile/` | Actualizar perfil |
| GET | `/api/users/<username>/` | Perfil público |

### Rutas
| Método | URL | Descripción |
|--------|-----|-------------|
| GET | `/api/routes/` | Listar rutas públicas |
| POST | `/api/routes/create/` | Subir ruta (GPX) |
| GET | `/api/routes/my/` | Mis rutas |
| GET | `/api/routes/<id>/` | Detalle de ruta |
| GET | `/api/routes/<id>/download/` | Descargar GPX |
| POST | `/api/routes/<id>/like/` | Like/Unlike |
| GET/POST | `/api/routes/<id>/comments/` | Comentarios |

## Puesta en marcha

### 1. Copiar variables de entorno
```bash
cp backend/.env.example backend/.env
# Edita backend/.env con tus claves
```

### 2. Levantar con Docker
```bash
docker-compose up --build
```

### 3. Crear superusuario (primera vez)
```bash
docker exec -it bicirutas_backend python manage.py createsuperuser
```

### Servicios disponibles
| Servicio | URL |
|---------|-----|
| API Django | http://localhost:8000 |
| Admin Django | http://localhost:8000/admin |
| pgAdmin | http://localhost:5050 |
| Frontend Web | http://localhost:5173 |

## Progreso

### Backend
- [x] Estructura Django con GeoDjango
- [x] Modelos: UserProfile, Route, Like, Comment
- [x] API REST: CRUD de rutas
- [x] Subida y parseo de archivos GPX
- [x] Descarga de GPX con contador
- [x] Sistema de likes
- [x] Comentarios
- [x] Auth por email (django-allauth)
- [x] OAuth: Google, Strava, Apple
- [x] JWT (access + refresh token)
- [ ] Búsqueda geoespacial de rutas cercanas
- [ ] Filtros avanzados (distancia, desnivel, zona)
- [ ] Notificaciones

### Frontend Web
- [x] Layout base y navegación (Navbar, rutas protegidas)
- [x] Mapa interactivo con Leaflet
- [x] Listado de rutas públicas
- [x] Detalle de ruta con track en mapa y estadísticas
- [x] Subida de GPX con parseo automático
- [x] Descarga de GPX
- [x] Likes y comentarios
- [x] Eliminar ruta (solo autor)
- [x] Autenticación: login y registro por email
- [x] Perfil de usuario con sus rutas
- [ ] Filtros en el listado (dificultad, distancia)
- [ ] OAuth social (Google, Strava, Apple) en el frontend
- [ ] Editar perfil (bio, avatar, ubicación)
- [ ] Página de usuario público

### Mobile (React Native)
- [ ] Configuración inicial
- [ ] Navegación base
- [ ] Mapa con rutas
- [ ] Subida de tracks
