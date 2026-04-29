import { Routes, Route, Link } from 'react-router-dom'
import { LayoutDashboard, TestTube, Tag } from 'lucide-react'
import DashboardPage from './pages/DashboardPage'
import TestPage from './pages/TestPage'
import LabelPage from './pages/LabelPage'

function App() {
  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      <nav className="bg-white border-b border-gray-200 px-6 py-3 flex gap-6 items-center">
        <Link to="/" className="flex items-center gap-2 hover:text-blue-600">
          <LayoutDashboard size={20} />
          <span className="font-semibold">Dashboard</span>
        </Link>
        <Link to="/test" className="flex items-center gap-2 hover:text-blue-600">
          <TestTube size={20} />
          <span className="font-semibold">Test</span>
        </Link>
        <Link to="/label" className="flex items-center gap-2 hover:text-blue-600">
          <Tag size={20} />
          <span className="font-semibold">Label</span>
        </Link>
      </nav>
      <main className="p-6">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/test" element={<TestPage />} />
          <Route path="/label" element={<LabelPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
