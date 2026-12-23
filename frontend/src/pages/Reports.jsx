import { useEffect, useState } from 'react'
import { CheckCircle2, Download, FilePlus2 } from 'lucide-react'
import { reportsApi } from '../api/client.js'

export default function Reports() {
  const [reports, setReports] = useState([])
  const [query, setQuery] = useState('')
  const [visionId, setVisionId] = useState('')
  const [generating, setGenerating] = useState(false)
  const [active, setActive] = useState(null)
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')

  const loadReports = async () => {
    try {
      const res = await reportsApi.list()
      setReports(res.data || [])
    } catch {
      /* ignore */
    }
  }

  useEffect(() => {
    loadReports()
  }, [])

  const handleGenerate = async (e) => {
    e.preventDefault()
    if (!query.trim()) return
    setGenerating(true)
    setError('')
    try {
      const res = await reportsApi.generate({
        query,
        vision_analysis_id: visionId.trim() || null,
      })
      setActive(res.data)
      setQuery('')
      await loadReports()
    } catch (err) {
      setError(err.response?.data?.detail || 'Report generation failed.')
    } finally {
      setGenerating(false)
    }
  }

  const handleApprove = async () => {
    if (!active) return
    try {
      const res = await reportsApi.approve(active.report_id, notes)
      setActive(res.data)
      setNotes('')
      await loadReports()
    } catch (err) {
      setError(err.response?.data?.detail || 'Approval failed.')
    }
  }

  const handleExport = () => {
    if (!active) return
    const blob = new Blob([JSON.stringify(active, null, 2)], {
      type: 'application/json',
    })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `intelligence_brief_${active.report_id}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">
          Intelligence Reports
        </h1>
        <p className="text-sm text-slate-400">
          Generate multi-agent intelligence briefs with source citations and human-review sign-off.
        </p>
      </div>

      <form
        onSubmit={handleGenerate}
        className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 grid grid-cols-1 md:grid-cols-4 gap-3"
      >
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Brief topic or intelligence question..."
          className="md:col-span-2 px-3 py-2 rounded bg-slate-950 border border-slate-700 text-sm text-slate-100"
        />
        <input
          type="text"
          value={visionId}
          onChange={(e) => setVisionId(e.target.value)}
          placeholder="Optional Vision Analysis ID"
          className="px-3 py-2 rounded bg-slate-950 border border-slate-700 text-sm text-slate-100"
        />
        <button
          type="submit"
          disabled={generating}
          className="inline-flex items-center justify-center gap-2 px-4 py-2 rounded bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-sm font-medium text-white"
        >
          <FilePlus2 className="w-4 h-4" />
          {generating ? 'Generating...' : 'Generate Brief'}
        </button>
      </form>

      {error && (
        <div className="p-3 rounded bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 space-y-2">
          <h2 className="text-sm font-semibold text-slate-200 mb-2">
            Saved Briefs ({reports.length})
          </h2>
          {reports.map((r) => (
            <button
              key={r.report_id}
              onClick={() => setActive(r)}
              className={`w-full text-left p-2.5 rounded border text-xs ${
                active?.report_id === r.report_id
                  ? 'border-emerald-500/40 bg-emerald-500/10'
                  : 'border-slate-800 bg-slate-950/60 hover:border-slate-700'
              }`}
            >
              <div className="font-medium text-slate-200 truncate">{r.query}</div>
              <div className="text-slate-400 mt-0.5">Status: {r.status}</div>
            </button>
          ))}
        </div>

        <div className="lg:col-span-2 p-5 rounded-lg border border-slate-800 bg-slate-900/60 space-y-4">
          {!active ? (
            <div className="text-xs text-slate-500">
              Select or generate an intelligence brief to review its findings.
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                <div>
                  <h2 className="text-base font-semibold text-slate-100">
                    {active.query}
                  </h2>
                  <div className="text-xs text-slate-400">
                    ID: {active.report_id} • Status:{' '}
                    <span className="text-emerald-300 font-medium">
                      {active.status}
                    </span>
                  </div>
                </div>
                <button
                  onClick={handleExport}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-xs text-slate-200"
                >
                  <Download className="w-3.5 h-3.5" />
                  Export JSON
                </button>
              </div>

              <Section title="Executive Summary">
                <p className="text-sm text-slate-200 whitespace-pre-wrap">
                  {active.brief?.executive_summary}
                </p>
              </Section>

              <Section title="Documented Facts">
                <ListItems items={active.brief?.documented_facts} />
              </Section>

              <Section title="Visual Analysis Summary">
                <p className="text-xs text-slate-300">
                  {active.brief?.visual_analysis_summary || 'None'}
                </p>
                {active.brief?.vision_uncertainty_note && (
                  <p className="text-xs text-amber-300 mt-1">
                    {active.brief.vision_uncertainty_note}
                  </p>
                )}
              </Section>

              <Section title="Cross-Report Connections">
                <ListItems items={active.brief?.cross_report_connections} />
              </Section>

              <Section title="Conflicts & Information Gaps">
                <ListItems items={active.brief?.conflicts_and_gaps} />
              </Section>

              <Section title="Source Citations">
                <ul className="text-xs text-slate-400 space-y-1">
                  {(active.brief?.citations || []).map((c, i) => (
                    <li key={i}>
                      • {c.filename} (p.{c.page_start}–{c.page_end})
                    </li>
                  ))}
                </ul>
              </Section>

              {active.status !== 'approved' && (
                <div className="pt-3 border-t border-slate-800 flex flex-wrap gap-2">
                  <input
                    type="text"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Analyst review notes..."
                    className="flex-1 px-3 py-1.5 rounded bg-slate-950 border border-slate-700 text-xs text-slate-100"
                  />
                  <button
                    onClick={handleApprove}
                    className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded bg-emerald-600 hover:bg-emerald-500 text-xs font-medium text-white"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    Approve Brief
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

function Section({ title, children }) {
  return (
    <div className="space-y-1">
      <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-400">
        {title}
      </h3>
      {children}
    </div>
  )
}

function ListItems({ items }) {
  if (!items || items.length === 0) {
    return <p className="text-xs text-slate-500">None reported.</p>
  }
  return (
    <ul className="text-xs text-slate-200 space-y-1 list-disc list-inside">
      {items.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ul>
  )
}
