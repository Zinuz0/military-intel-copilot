import { useState } from 'react'
import { Send } from 'lucide-react'
import { queryApi } from '../api/client.js'

export default function Copilot() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Ask any question about uploaded intelligence reports. Answers are grounded in retrieved chunks with source citations.',
    },
  ])
  const [input, setInput] = useState('')
  const [k, setK] = useState(5)
  const [minScore, setMinScore] = useState(0.3)
  const [loading, setLoading] = useState(false)

  const handleSend = async (e) => {
    e.preventDefault()
    const question = input.trim()
    if (!question || loading) return

    setMessages((prev) => [...prev, { role: 'user', text: question }])
    setInput('')
    setLoading(true)

    try {
      const res = await queryApi.ask(question, k, minScore)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: res.data.answer },
      ])
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: err.response?.data?.detail || 'Error querying RAG pipeline.',
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-[calc(100vh-3rem)] flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-100">AI Copilot</h1>
          <p className="text-sm text-slate-400">
            Grounded Q&amp;A over ingested intelligence reports with citations.
          </p>
        </div>

        <div className="flex items-center gap-4 text-xs text-slate-300">
          <label className="flex items-center gap-1.5">
            Top-K:
            <input
              type="number"
              min={1}
              max={20}
              value={k}
              onChange={(e) => setK(Number(e.target.value))}
              className="w-14 px-2 py-1 rounded bg-slate-900 border border-slate-700"
            />
          </label>
          <label className="flex items-center gap-1.5">
            Min Score:
            <input
              type="number"
              step={0.05}
              min={0}
              max={1}
              value={minScore}
              onChange={(e) => setMinScore(Number(e.target.value))}
              className="w-16 px-2 py-1 rounded bg-slate-900 border border-slate-700"
            />
          </label>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 rounded-lg border border-slate-800 bg-slate-900/50 space-y-4">
        {messages.map((m, idx) => (
          <div
            key={idx}
            className={`flex ${
              m.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-3xl px-4 py-3 rounded-lg text-sm whitespace-pre-wrap ${
                m.role === 'user'
                  ? 'bg-emerald-600/20 border border-emerald-500/30 text-slate-100'
                  : 'bg-slate-950 border border-slate-800 text-slate-200'
              }`}
            >
              {m.text}
            </div>
          </div>
        ))}
        {loading && (
          <div className="text-xs text-slate-400">Retrieving &amp; synthesizing...</div>
        )}
      </div>

      <form onSubmit={handleSend} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about locations, events, entities, or contradictions across reports..."
          className="flex-1 px-4 py-2.5 rounded-md bg-slate-900 border border-slate-700 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
        />
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-md bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-sm font-medium text-white"
        >
          <Send className="w-4 h-4" />
          Send
        </button>
      </form>
    </div>
  )
}
