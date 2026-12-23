import { useEffect, useMemo, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import L from 'leaflet'
import { documentsApi } from '../api/client.js'

// Fix default Leaflet marker icons in Vite bundles
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

function parseCoordString(raw) {
  const match = raw.match(
    /(\d{1,3}(?:\.\d+)?)\s*°?\s*([NS]),?\s*(\d{1,3}(?:\.\d+)?)\s*°?\s*([EW])/i,
  )
  if (!match) return null
  let lat = parseFloat(match[1])
  let lon = parseFloat(match[3])
  if (match[2].toUpperCase() === 'S') lat = -lat
  if (match[4].toUpperCase() === 'W') lon = -lon
  if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return null
  return { lat, lon }
}

export default function Geospatial() {
  const [docs, setDocs] = useState([])

  useEffect(() => {
    documentsApi.list().then((res) => setDocs(res.data || [])).catch(() => {})
  }, [])

  const markers = useMemo(() => {
    const items = []
    docs.forEach((doc) => {
      const locs = doc.metadata?.locations || []
      locs.forEach((loc) => {
        const parsed = parseCoordString(loc)
        if (parsed) {
          items.push({
            ...parsed,
            label: loc,
            filename: doc.filename,
            pages: doc.total_pages,
          })
        }
      })
    })
    return items
  }, [docs])

  const center = markers.length > 0 ? [markers[0].lat, markers[0].lon] : [25.0, 45.0]

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">
          Geospatial Intelligence
        </h1>
        <p className="text-sm text-slate-400">
          Coordinates extracted from ingested reports plotted on an interactive map.
        </p>
      </div>

      <div className="h-[520px] rounded-lg overflow-hidden border border-slate-800">
        <MapContainer center={center} zoom={3} className="h-full w-full">
          <TileLayer
            attribution="&copy; OpenStreetMap contributors"
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {markers.map((m, idx) => (
            <Marker key={idx} position={[m.lat, m.lon]}>
              <Popup>
                <div className="text-xs text-slate-900">
                  <div className="font-semibold">{m.label}</div>
                  <div>Report: {m.filename}</div>
                  <div>Total pages: {m.pages}</div>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>

      <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60">
        <h2 className="text-sm font-semibold text-slate-200 mb-2">
          Extracted Coordinate References ({markers.length})
        </h2>
        {markers.length === 0 ? (
          <p className="text-xs text-slate-500">
            No lat/lon coordinates extracted yet (e.g. 34.05°N, 118.24°W). Upload a report with coordinates to plot markers.
          </p>
        ) : (
          <ul className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
            {markers.map((m, i) => (
              <li
                key={i}
                className="p-2 rounded bg-slate-950 border border-slate-800 flex justify-between"
              >
                <span className="text-emerald-300">{m.label}</span>
                <span className="text-slate-400">{m.filename}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
