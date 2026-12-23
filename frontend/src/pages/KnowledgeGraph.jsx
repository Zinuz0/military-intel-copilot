import { useEffect, useState } from 'react'
import { graphApi } from '../api/client.js'

const TYPE_COLORS = {
  document: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
  location: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
  organization: 'bg-violet-500/20 text-violet-300 border-violet-500/40',
  infrastructure: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
  event: 'bg-rose-500/20 text-rose-300 border-rose-500/40',
  date: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40',
  person: 'bg-pink-500/20 text-pink-300 border-pink-500/40',
}

export default function KnowledgeGraph() {
  const [entities, setEntities] = useState([])
  const [relationships, setRelationships] = useState([])
  const [typeFilter, setTypeFilter] = useState('')
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    graphApi
      .entities(typeFilter || undefined, 100)
      .then((res) => setEntities(res.data?.entities || []))
      .catch(() => {})
    graphApi
      .relationships(undefined, 100)
      .then((res) => setRelationships(res.data?.relationships || []))
      .catch(() => {})
  }, [typeFilter])

  const inspectEntity = async (entityId) => {
    try {
      const res = await graphApi.entity(entityId, 1)
      setSelected(res.data)
    } catch {
      setSelected(null)
    }
  }

  const handleClearGraph = async () => {
    try {
      await graphApi.clear()
      setEntities([])
      setRelationships([])
      setSelected(null)
    } catch {
      /* ignore */
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-100">Knowledge Graph</h1>
          <p className="text-sm text-slate-400">
            Explore extracted entities, cross-document connections, and source provenance.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="px-3 py-1.5 rounded bg-slate-900 border border-slate-700 text-xs text-slate-200"
          >
            <option value="">All Entity Types</option>
            <option value="location">Locations</option>
            <option value="organization">Organizations</option>
            <option value="infrastructure">Infrastructure</option>
            <option value="event">Events</option>
            <option value="date">Dates</option>
            <option value="person">Persons</option>
            <option value="document">Documents</option>
          </select>
          <button
            onClick={handleClearGraph}
            className="px-3 py-1.5 rounded bg-rose-500/15 hover:bg-rose-500/25 border border-rose-500/30 text-xs font-medium text-rose-300"
          >
            Clear Graph
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 p-4 rounded-lg border border-slate-800 bg-slate-900/60 space-y-4">
          <h2 className="text-sm font-semibold text-slate-200">
            Entities ({entities.length}) — click a node to inspect connections
          </h2>
          {entities.length === 0 ? (
            <p className="text-xs text-slate-500">
              No graph nodes found. Upload a report and click &quot;Build KG&quot; in Document Intelligence.
            </p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {entities.map((ent) => (
                <button
                  key={ent.entity_id}
                  onClick={() => inspectEntity(ent.entity_id)}
                  className={`px-2.5 py-1 rounded border text-xs font-medium ${
                    TYPE_COLORS[ent.type] || 'bg-slate-800 text-slate-300 border-slate-700'
                  }`}
                >
                  {ent.name}{' '}
                  <span className="opacity-70">({ent.source_count})</span>
                </button>
              ))}
            </div>
          )}

          <div className="pt-4 border-t border-slate-800">
            <h3 className="text-xs font-semibold text-slate-300 uppercase mb-2">
              Recent Relationships ({relationships.length})
            </h3>
            <div className="max-h-64 overflow-y-auto space-y-1.5 text-xs">
              {relationships.slice(0, 40).map((rel, i) => (
                <div
                  key={i}
                  className="p-2 rounded bg-slate-950 border border-slate-800 flex flex-wrap items-center justify-between gap-2"
                >
                  <span>
                    <span className="text-slate-200 font-medium">{rel.source_name}</span>{' '}
                    <span className="text-emerald-400">--[{rel.relation}]--&gt;</span>{' '}
                    <span className="text-slate-200 font-medium">{rel.target_name}</span>
                  </span>
                  <span className="text-slate-500">
                    {rel.filename}
                    {rel.page ? ` p.${rel.page}` : ''}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 space-y-3">
          <h2 className="text-sm font-semibold text-slate-200">
            Entity Neighborhood
          </h2>
          {!selected ? (
            <p className="text-xs text-slate-500">
              Select an entity node to view connected entities and related reports.
            </p>
          ) : (
            <div className="space-y-3 text-xs">
              <div>
                <div className="text-base font-semibold text-slate-100">
                  {selected.entity.name}
                </div>
                <div className="text-slate-400">
                  Type: {selected.entity.type} • {selected.entity.entity_id}
                </div>
              </div>

              <div>
                <div className="font-semibold text-slate-300 mb-1">
                  Related Reports ({selected.related_documents?.length || 0})
                </div>
                <ul className="space-y-1 text-slate-400">
                  {selected.related_documents?.map((d) => (
                    <li key={d.document_id}>• {d.filename}</li>
                  ))}
                </ul>
              </div>

              <div>
                <div className="font-semibold text-slate-300 mb-1">
                  Connected Neighbors ({selected.neighbors?.length || 0})
                </div>
                <ul className="space-y-1">
                  {selected.neighbors?.map((n) => (
                    <li key={n.entity_id}>
                      <button
                        onClick={() => inspectEntity(n.entity_id)}
                        className="text-emerald-300 hover:underline"
                      >
                        {n.name} ({n.type})
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
