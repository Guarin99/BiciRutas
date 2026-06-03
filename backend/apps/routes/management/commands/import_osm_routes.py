"""
Importa rutas ciclistas de OpenStreetMap (Overpass API) para la comarca
de La Manchuela de Cuenca y las carga en la base de datos de Offroad La Manchuela.

Uso:
    python manage.py import_osm_routes
    python manage.py import_osm_routes --dry-run   # Solo muestra lo que importaría
    python manage.py import_osm_routes --user admin # Usuario autor de las rutas
"""

import io
import math
import time
import requests
import gpxpy
import gpxpy.gpx

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.contrib.gis.geos import LineString, Point

from apps.routes.models import Route

# ── Configuración de la zona ──────────────────────────────────────────────────
# Bounding box de La Manchuela de Cuenca (sur,oeste,norte,este)
BBOX = "39.15,-2.35,39.85,-1.30"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

OVERPASS_QUERY = """
[out:json][timeout:120];
(
  relation["route"="bicycle"]["name"]({bbox});
  relation["route"="mtb"]["name"]({bbox});
);
out geom;
""".format(bbox=BBOX)

OVERPASS_HEADERS = {
    'User-Agent': 'OffroadLaManchuela/1.0 (info@offroadlamanchuela.es)',
}

DIFFICULTY_MAP = {
    'mtb': 'hard',
    'bicycle': 'medium',
}


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def route_to_gpx(name, points):
    """Convierte una lista de (lat, lon) a bytes GPX."""
    gpx = gpxpy.gpx.GPX()
    track = gpxpy.gpx.GPXTrack(name=name)
    gpx.tracks.append(track)
    segment = gpxpy.gpx.GPXTrackSegment()
    track.segments.append(segment)
    for lat, lon in points:
        segment.points.append(gpxpy.gpx.GPXTrackPoint(lat, lon))
    return gpx.to_xml().encode('utf-8')


def extract_points_from_relation(relation):
    """Extrae lista ordenada de (lat, lon) de los members de una relación OSM."""
    ways = {}
    for member in relation.get('members', []):
        if member.get('type') == 'way' and 'geometry' in member:
            way_id = member['ref']
            coords = [(g['lat'], g['lon']) for g in member['geometry']]
            ways[way_id] = coords

    if not ways:
        return []

    # Encadena los ways en una polilínea continua
    segments = list(ways.values())
    if not segments:
        return []

    chain = list(segments[0])
    remaining = segments[1:]

    for _ in range(len(remaining)):
        last = chain[-1]
        best_idx = None
        best_dist = float('inf')
        reverse = False

        for i, seg in enumerate(remaining):
            d1 = abs(seg[0][0] - last[0]) + abs(seg[0][1] - last[1])
            d2 = abs(seg[-1][0] - last[0]) + abs(seg[-1][1] - last[1])
            if d1 < best_dist:
                best_dist, best_idx, reverse = d1, i, False
            if d2 < best_dist:
                best_dist, best_idx, reverse = d2, i, True

        if best_idx is None:
            break

        seg = remaining.pop(best_idx)
        if reverse:
            seg = list(reversed(seg))
        chain.extend(seg[1:])

    return chain


def compute_distance_km(points):
    total = 0.0
    for i in range(1, len(points)):
        total += haversine_km(points[i-1][0], points[i-1][1], points[i][0], points[i][1])
    return round(total, 2)


class Command(BaseCommand):
    help = 'Importa rutas ciclistas de OpenStreetMap para La Manchuela de Cuenca'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Muestra rutas sin importar')
        parser.add_argument('--user', type=str, default=None, help='Username del autor de las rutas')

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        username = options['user']

        # Obtener o crear usuario sistema para las rutas importadas
        if username:
            try:
                author = User.objects.get(username=username)
            except User.DoesNotExist:
                raise CommandError(f'Usuario "{username}" no existe')
        else:
            author, created = User.objects.get_or_create(
                username='offroad_osm',
                defaults={
                    'email': 'osm@offroadlamanchuela.es',
                    'first_name': 'Offroad',
                    'last_name': 'OSM',
                    'is_active': True,
                }
            )
            if created:
                author.set_unusable_password()
                author.save()
                self.stdout.write(f'  Usuario sistema creado: {author.username}')

        # Consultar Overpass API
        self.stdout.write('Consultando OpenStreetMap (Overpass API)...')
        try:
            resp = requests.post(
                OVERPASS_URL,
                data={'data': OVERPASS_QUERY},
                headers=OVERPASS_HEADERS,
                timeout=130,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            raise CommandError(f'Error al consultar Overpass API: {e}')

        relations = [e for e in data.get('elements', []) if e.get('type') == 'relation']
        self.stdout.write(f'  Relaciones encontradas: {len(relations)}')

        imported = 0
        skipped = 0

        for rel in relations:
            tags = rel.get('tags', {})
            name = tags.get('name', '').strip()
            route_type = tags.get('route', 'bicycle')

            if not name:
                continue

            # Saltar si ya existe
            if Route.objects.filter(title=name).exists():
                self.stdout.write(f'  [SKIP] Ya existe: {name}')
                skipped += 1
                continue

            points = extract_points_from_relation(rel)
            if len(points) < 5:
                self.stdout.write(f'  [SKIP] Puntos insuficientes ({len(points)}): {name}')
                skipped += 1
                continue

            distance_km = compute_distance_km(points)
            difficulty = DIFFICULTY_MAP.get(route_type, 'medium')

            description = tags.get('description', '') or tags.get('note', '') or \
                f'Ruta ciclista por La Manchuela de Cuenca. Importada desde OpenStreetMap.'

            self.stdout.write(f'  [RUTA] {name} — {distance_km} km — {difficulty}')

            if dry_run:
                continue

            try:
                gpx_bytes = route_to_gpx(name, points)
                gpx_file = ContentFile(gpx_bytes, name=f'{name[:60].replace("/", "-")}.gpx')

                route = Route(
                    author=author,
                    title=name,
                    description=description,
                    difficulty=difficulty,
                    distance_km=distance_km,
                    is_public=True,
                    tags='manchuela,cuenca,ciclismo,osm',
                )
                route.gpx_file.save(gpx_file.name, gpx_file, save=False)

                # Geometría
                coords_lonlat = [(lon, lat) for lat, lon in points]
                if len(coords_lonlat) >= 2:
                    route.track = LineString(coords_lonlat)
                    route.start_point = Point(coords_lonlat[0])
                    route.end_point = Point(coords_lonlat[-1])

                route.save()
                imported += 1
                self.stdout.write(self.style.SUCCESS(f'    ✓ Importada'))

                time.sleep(0.3)  # Respetar rate limit

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'    ✗ Error: {e}'))
                skipped += 1

        self.stdout.write('')
        if dry_run:
            self.stdout.write(self.style.WARNING('Modo dry-run — nada importado.'))
        else:
            self.stdout.write(self.style.SUCCESS(
                f'Importación completada: {imported} rutas importadas, {skipped} omitidas.'
            ))
