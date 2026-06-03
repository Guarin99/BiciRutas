import { MapContainer, TileLayer, Polyline, Marker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

// Fix leaflet default icon
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

export default function MapView({ coordinates, center, zoom = 13 }) {
  const mapCenter = center ||
    (coordinates?.length ? [coordinates[0][1], coordinates[0][0]] : [40.416775, -3.703790])

  const positions = coordinates?.map(([lng, lat]) => [lat, lng]) || []

  return (
    <MapContainer center={mapCenter} zoom={zoom} className="rounded-xl overflow-hidden" style={{ height: '400px' }}>
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {positions.length > 1 && (
        <>
          <Polyline positions={positions} color="#16a34a" weight={3} />
          <Marker position={positions[0]}>
            <Popup>Inicio</Popup>
          </Marker>
          <Marker position={positions[positions.length - 1]}>
            <Popup>Fin</Popup>
          </Marker>
        </>
      )}
    </MapContainer>
  )
}
