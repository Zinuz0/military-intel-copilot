import { useEffect, useState } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts'
import { documentsApi, visionApi, reportsApi, graphApi } from '../api/client.js'

export default function Dashboard({ onNavigate }) {
  const [docs, setDocs] = useState([])
  const [analyses, setAnalyses] = useState([])
  const [reports, setReports] = useState([])
  const [entities, setEntities] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.allSettled([
      documentsApi.list(),
      visionApi.list(),
      reportsApi.list(),
      graphApi.entities(undefined, 200),
    ]).then(([dRes, vRes, rRes, gRes]) => {
      if (dRes.status === 'fulfilled') setDocs(dRes.value.data || [])
      if (vRes.status === 'fulfilled') setAnalyses(vRes.value.data || [])
      if (rRes.status === 'fulfilled') setReports(rRes.value.data || [])
      if (gRes.status === 'fulfilled') setEntities(gRes.value.data?.entities || [])
      if (
        dRes.status === 'rejected' &&
        vRes.status === 'rejected' &&
        rRes.status === 'rejected'
      ) {
        setError('Backend API unreachable. Start FastAPI on port 8000.')
      }
    })
  }, [])

  const entityCounts = Object.entries(
    entities.reduce((acc, e) => {
      const t = e.type || 'unknown'
      acc[t] = (acc[t] || 0) + 1
      return acc
    }, {}),
  ).map(([type, count]) => ({ type, count }))

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Analyst Dashboard</h1>
        <p className="text-sm text-slate-400">
          System overview across ingested reports, imagery analyses, and briefs.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-md bg-amber-500/10 border border-amber-500/30 text-amber-300 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Uploaded Reports"
          value={docs.length}
          action={() => onNavigate('documents')}
        />
        <StatCard
          label="Vision Analyses"
          value={analyses.length}
          action={() => onNavigate('vision')}
        />
        <StatCard
          label="Knowledge Graph Nodes"
          value={entities.length}
          action={() => onNavigate('graph')}
        />
        <StatCard
          label="Intelligence Briefs"
          value={reports.length}
          action={() => onNavigate('reports')}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60">
          <h2 className="text-sm font-semibold text-slate-200 mb-3">
            Knowledge Graph Entity Breakdown
          </h2>
          {entityCounts.length === 0 ? (
            <div className="h-56 flex items-center justify-center text-xs text-slate-500">
              No graph entities extracted yet.
            </div>
          ) : (
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={entityCounts}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="type" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      borderColor: '#334155',
                      fontSize: '12px',
                    }}
                  />
                  <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 space-y-4">
          <h2 className="text-sm font-semibold text-slate-200">
            Recent Intelligence Briefs
          </h2>
          {reports.length === 0 ? (
            <p className="text-xs text-slate-500">
              No intelligence briefs generated yet.
            </p>
          ) : (
            <ul className="space-y-2">
              {reports.slice(0, 5).map((r) => (
                <li
                  key={r.report_id}
                  className="p-2.5 rounded border border-slate-800 bg-slate-950/60 flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <div className="text-sm text-slate-200 truncate">{r.query}</div>
                    <div className="text-[11px] text-slate-500">
                      {r.created_at?.slice(0, 19).replace('T', ' ')}
                    </div>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[11px] font-medium shrink-0 ${
                      r.status === 'approved'
                        ? 'bg-emerald-500/15 text-emerald-300'
                        : 'bg-amber-500/15 text-amber-300'
                    }`}
                  >
                    {r.status}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60">
        <h2 className="text-sm font-semibold text-slate-200 mb-3">
          Recent Satellite Analyses
        </h2>
        {analyses.length === 0 ? (
          <p className="text-xs text-slate-500">No satellite analyses run yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {analyses.slice(0, 6).map((a) => (
              <div
                key={a.analysis_id}
                className="p-3 rounded border border-slate-800 bg-slate-950/60 text-xs space-y-1"
              >
                <div className="font-medium text-slate-200 uppercase">{a.type}</div>
                <div className="text-slate-400 truncate">ID: {a.analysis_id}</div>
                {a.type === 'comparison' ? (
                  <div className="text-emerald-300">
                    Change: {a.change_report?.overall_change_pct ?? 0}% (
                    {a.change_report?.total_changed_regions ?? 0} regions)
                  </div>
                ) : (
                  <div className="text-slate-300">
                    Objects: {Object.keys(a.object_counts || {}).length} classes
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function StatCard({ label, value, action }) {
  return (
    <button
      onClick={action}
      className="text-left p-4 rounded-lg border border-slate-800 bg-slate-900/60 hover:border-slate-700 transition-colors"
    >
      <div className="text-xs text-slate-400">{label}</div>
      <div className="text-2xl font-semibold text-slate-100 mt-1">{value}</div>
    </button>
  )
}
