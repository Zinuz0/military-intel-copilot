import { useState } from 'react'
import {
  LayoutDashboard,
  FileText,
  MessageSquare,
  MapPin,
  Satellite,
  Share2,
  ClipboardList,
  ShieldAlert,
} from 'lucide-react'

import Dashboard from './pages/Dashboard.jsx'
import Documents from './pages/Documents.jsx'
import Copilot from './pages/Copilot.jsx'
import Geospatial from './pages/Geospatial.jsx'
import SatelliteVision from './pages/SatelliteVision.jsx'
import KnowledgeGraph from './pages/KnowledgeGraph.jsx'
import Reports from './pages/Reports.jsx'

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'documents', label: 'Document Intelligence', icon: FileText },
  { id: 'copilot', label: 'AI Copilot', icon: MessageSquare },
  { id: 'geospatial', label: 'Geospatial Intel', icon: MapPin },
  { id: 'vision', label: 'Satellite Imagery', icon: Satellite },
  { id: 'graph', label: 'Knowledge Graph', icon: Share2 },
  { id: 'reports', label: 'Intelligence Reports', icon: ClipboardList },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  const renderPage = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard onNavigate={setActiveTab} />
      case 'documents':
        return <Documents />
      case 'copilot':
        return <Copilot />
      case 'geospatial':
        return <Geospatial />
      case 'vision':
        return <SatelliteVision />
      case 'graph':
        return <KnowledgeGraph />
      case 'reports':
        return <Reports />
      default:
        return <Dashboard onNavigate={setActiveTab} />
    }
  }

  return (
    <div className="min-h-screen flex bg-slate-950 text-slate-100">
      <aside className="w-64 shrink-0 border-r border-slate-800 bg-slate-900/70 flex flex-col">
        <div className="p-4 border-b border-slate-800 flex items-center gap-2.5">
          <ShieldAlert className="w-6 h-6 text-emerald-400 shrink-0" />
          <div>
            <div className="text-sm font-semibold tracking-wide text-slate-100">
              INTEL COPILOT
            </div>
            <div className="text-[11px] text-slate-400">
              Research &amp; Analysis Workstation
            </div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id
            return (
              <button
                key={id}
                onClick={() => setActiveTab(id)}
                className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  active
                    ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                    : 'text-slate-300 hover:bg-slate-800/80 hover:text-white border border-transparent'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{label}</span>
              </button>
            )
          })}
        </nav>

        <div className="p-3 border-t border-slate-800 text-[11px] text-slate-500 leading-relaxed">
          Synthetic &amp; public data only. All assessments require human analyst review.
        </div>
      </aside>

      <main className="flex-1 min-w-0 p-6 overflow-y-auto">{renderPage()}</main>
    </div>
  )
}
