import { useEffect, useState } from 'react'
import { Upload, Trash2, Share2, Search } from 'lucide-react'
import { documentsApi, graphApi, queryApi } from '../api/client.js'

export default function Documents() {
  const [docs, setDocs] = useState([])
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [statusMsg, setStatusMsg] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [searchAnswer, setSearchAnswer] = useState('')
  const [searching, setSearching] = useState(false)

  const loadDocs = async () => {
    try {
      const res = await documentsApi.list()
      setDocs(res.data || [])
    } catch {
      setStatusMsg('Failed to load documents from backend.')
    }
  }

  useEffect(() => {
    loadDocs()
  }, [])

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!file) return
    setUploading(true)
    setStatusMsg('')
    try {
      const res = await documentsApi.upload(file)
      setStatusMsg(
        `Uploaded (${res.data.pages} pages, ${res.data.chunks} chunks).`,
      )
      setFile(null)
      await loadDocs()
    } catch (err) {
      setStatusMsg(err.response?.data?.detail || 'Upload failed.')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (id) => {
    try {
      await documentsApi.remove(id)
      setStatusMsg('Document deleted.')
      await loadDocs()
    } catch (err) {
      setStatusMsg(err.response?.data?.detail || 'Delete failed.')
    }
  }

  const handleBuildGraph = async (id) => {
    setStatusMsg('Extracting Knowledge Graph entities & relationships...')
    try {
      const res = await graphApi.buildForDocument(id)
      setStatusMsg(
        `Graph updated: +${res.data.nodes_added} nodes, +${res.data.edges_added} edges.`,
      )
    } catch (err) {
      setStatusMsg(err.response?.data?.detail || 'Graph extraction failed.')
    }
  }

  const handleSemanticSearch = async (e) => {
    e.preventDefault()
    if (!searchQuery.trim()) return
    setSearching(true)
    try {
      const res = await queryApi.ask(searchQuery)
      setSearchAnswer(res.data.answer)
    } catch (err) {
      setSearchAnswer(err.response?.data?.detail || 'Search failed.')
    } finally {
      setSearching(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">
          Document Intelligence
        </h1>
        <p className="text-sm text-slate-400">
          Upload PDF intelligence reports, inspect extracted entities, and index into the Knowledge Graph.
        </p>
      </div>

      <form
        onSubmit={handleUpload}
        className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 flex flex-wrap items-center gap-3"
      >
        <input
          type="file"
          accept=".pdf"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="text-sm text-slate-300 file:mr-3 file:py-1.5 file:px-3 file:rounded file:border-0 file:bg-slate-800 file:text-slate-200 hover:file:bg-slate-700"
        />
        <button
          type="submit"
          disabled={!file || uploading}
          className="inline-flex items-center gap-2 px-4 py-2 rounded bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-sm font-medium text-white"
        >
          <Upload className="w-4 h-4" />
          {uploading ? 'Processing...' : 'Upload PDF'}
        </button>
        {statusMsg && <span className="text-xs text-slate-300">{statusMsg}</span>}
      </form>

      <form
        onSubmit={handleSemanticSearch}
        className="p-4 rounded-lg border border-slate-800 bg-slate-900/60 space-y-3"
      >
        <div className="flex gap-2">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Quick semantic search across uploaded reports..."
            className="flex-1 px-3 py-2 rounded bg-slate-950 border border-slate-700 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={searching}
            className="inline-flex items-center gap-2 px-4 py-2 rounded bg-slate-800 hover:bg-slate-700 text-sm font-medium text-slate-100"
          >
            <Search className="w-4 h-4" />
            {searching ? 'Searching...' : 'Search'}
          </button>
        </div>
        {searchAnswer && (
          <div className="p-3 rounded bg-slate-950 border border-slate-800 text-sm text-slate-200 whitespace-pre-wrap">
            {searchAnswer}
          </div>
        )}
      </form>

      <div className="rounded-lg border border-slate-800 bg-slate-900/60 overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-900 border-b border-slate-800 text-xs text-slate-400 uppercase">
            <tr>
              <th className="px-4 py-3">Filename</th>
              <th className="px-4 py-3">Pages</th>
              <th className="px-4 py-3">Chunks</th>
              <th className="px-4 py-3">Locations</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {docs.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-4 py-6 text-center text-xs text-slate-500">
                  No documents uploaded yet.
                </td>
              </tr>
            ) : (
              docs.map((doc) => {
                const docId = doc._id?.$oid || doc._id || doc.id
                const locs = doc.metadata?.locations || []
                return (
                  <tr key={docId} className="hover:bg-slate-800/40">
                    <td className="px-4 py-3 font-medium text-slate-200">
                      {doc.filename}
                    </td>
                    <td className="px-4 py-3 text-slate-300">{doc.total_pages}</td>
                    <td className="px-4 py-3 text-slate-300">{doc.total_chunks}</td>
                    <td className="px-4 py-3 text-xs text-slate-400">
                      {locs.slice(0, 3).join(', ') || '—'}
                    </td>
                    <td className="px-4 py-3 text-right space-x-2">
                      <button
                        onClick={() => handleBuildGraph(docId)}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-emerald-300"
                      >
                        <Share2 className="w-3.5 h-3.5" />
                        Build KG
                      </button>
                      <button
                        onClick={() => handleDelete(docId)}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-rose-500/10 hover:bg-rose-500/20 text-xs text-rose-300"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                        Delete
                      </button>
                    </td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
