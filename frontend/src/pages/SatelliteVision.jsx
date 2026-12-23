import { useState } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from 'recharts'
import { AlertTriangle, Satellite } from 'lucide-react'
import { API_BASE_URL, visionApi } from '../api/client.js'

function toOutputUrl(filePath) {
  if (!filePath) return null
  const parts = filePath.split(/[\\/]/)
  const filename = parts[parts.length - 1]
  return `${API_BASE_URL}/vision/outputs/${filename}`
}

export default function SatelliteVision() {
  const [mode, setMode] = useState('compare')
  const [singleFile, setSingleFile] = useState(null)
  const [beforeFile, setBeforeFile] = useState(null)
  const [afterFile, setAfterFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleRun = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      if (mode === 'single') {
        if (!singleFile) return
        const res = await visionApi.upload(singleFile)
        setResult(res.data)
      } else {
        if (!beforeFile || !afterFile) return
        const res = await visionApi.compare(beforeFile, afterFile)
        setResult(res.data)
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Vision analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-100">
            Satellite Imagery Analysis
          </h1>
          <p className="text-sm text-slate-400">
            YOLO object detection, land-cover segmentation, and before/after change detection.
          </p>
        </div>

        <div className="flex rounded-md border border-slate-700 overflow-hidden text-xs">
          <button
            onClick={() => setMode('compare')}
            className={`px-3 py-1.5 ${
              mode === 'compare' ? 'bg-emerald-600 text-white' : 'bg-slate-900 text-slate-300'
            }`}
          >
            Compare Pair
          </button>
          <button
            onClick={() => setMode('single')}
            className={`px-3 py-1.5 ${
              mode === 'single' ? 'bg-emerald-600 text-white' : 'bg-slate-900 text-slate-300'
            }`}
          >
            Single Image
          </button>
        </div>
      </div>

      <form
        onSubmit={handleRun}
        className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 flex flex-wrap items-center gap-4"
      >
        {mode === 'single' ? (
          <input
            type="file"
            accept=".jpg,.jpeg,.png,.tif,.tiff"
            onChange={(e) => setSingleFile(e.target.files?.[0] || null)}
            className="text-sm text-slate-300"
          />
        ) : (
          <>
            <label className="text-xs text-slate-300 space-y-1">
              <div>Before Image</div>
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.tif,.tiff"
                onChange={(e) => setBeforeFile(e.target.files?.[0] || null)}
                className="text-xs text-slate-300"
              />
            </label>
            <label className="text-xs text-slate-300 space-y-1">
              <div>After Image</div>
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.tif,.tiff"
                onChange={(e) => setAfterFile(e.target.files?.[0] || null)}
                className="text-xs text-slate-300"
              />
            </label>
          </>
        )}

        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center gap-2 px-4 py-2 rounded bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-sm font-medium text-white"
        >
          <Satellite className="w-4 h-4" />
          {loading ? 'Analyzing...' : 'Run Analysis'}
        </button>
      </form>

      {error && (
        <div className="p-3 rounded bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-6">
          {result.change_report?.uncertainty_note && (
            <div className="p-3 rounded-md bg-amber-500/10 border border-amber-500/30 flex items-start gap-2.5 text-xs text-amber-200">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
              <span>{result.change_report.uncertainty_note}</span>
            </div>
          )}

          {result.type === 'comparison' ? (
            <>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <ImageCard
                  title="Before (Detections)"
                  src={toOutputUrl(result.annotated_paths?.before_detections)}
                />
                <ImageCard
                  title="After (Detections)"
                  src={toOutputUrl(result.annotated_paths?.after_detections)}
                />
                <ImageCard
                  title={`Change Map (${result.change_report?.overall_change_pct ?? 0}%)`}
                  src={toOutputUrl(result.annotated_paths?.diff)}
                />
              </div>

              <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60">
                <h2 className="text-sm font-semibold text-slate-200 mb-3">
                  Land-Cover Distribution (% Before vs After)
                </h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={result.change_report?.segment_deltas || []}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                      <XAxis dataKey="category" stroke="#94a3b8" fontSize={12} />
                      <YAxis stroke="#94a3b8" fontSize={12} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: '#0f172a',
                          borderColor: '#334155',
                          fontSize: '12px',
                        }}
                      />
                      <Legend />
                      <Bar dataKey="before_pct" name="Before %" fill="#64748b" />
                      <Bar dataKey="after_pct" name="After %" fill="#10b981" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <ImageCard
                title="YOLO Detections"
                src={toOutputUrl(result.annotated_paths?.detections)}
              />
              <ImageCard
                title="Land-Cover Segmentation"
                src={toOutputUrl(result.annotated_paths?.segments)}
              />
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function ImageCard({ title, src }) {
  return (
    <div className="rounded-lg border border-slate-800 bg-slate-900/60 overflow-hidden">
      <div className="px-3 py-2 border-b border-slate-800 text-xs font-medium text-slate-300">
        {title}
      </div>
      {src ? (
        <img src={src} alt={title} className="w-full h-64 object-contain bg-slate-950" />
      ) : (
        <div className="h-64 flex items-center justify-center text-xs text-slate-500">
          No image available
        </div>
      )}
    </div>
  )
}
