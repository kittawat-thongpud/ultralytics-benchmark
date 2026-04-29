import { useEffect, useState } from 'react'
import { Activity, BarChart3, CheckCircle2, Clock, AlertCircle } from 'lucide-react'
import type { BenchmarkJob } from '../core/types'
import { getSummary, listJobs } from '../services/api'

function StatCard({ label, value, icon: Icon, color }: {
  label: string; value: string | number; icon: any; color: string
}) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 flex items-center gap-3">
      <div className={`p-2 rounded-md ${color}`}><Icon size={20} /></div>
      <div><p className="text-sm text-gray-500">{label}</p><p className="text-xl font-bold">{value}</p></div>
    </div>
  )
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    pending: 'bg-yellow-100 text-yellow-800',
    queued: 'bg-blue-100 text-blue-800',
    running: 'bg-purple-100 text-purple-800',
    completed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800',
  }
  return (
    <span className={`px-2 py-1 rounded text-xs font-medium ${colors[status] || 'bg-gray-100'}`}>
      {status}
    </span>
  )
}

function DashboardPage() {
  const [summary, setSummary] = useState({
    total_jobs: 0, completed_jobs: 0, failed_jobs: 0,
    pending_jobs: 0, running_jobs: 0, average_inference_time_ms: null, formats_tested: [] as string[]
  })
  const [jobs, setJobs] = useState<BenchmarkJob[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    async function load() {
      try {
        const [s, j] = await Promise.all([getSummary(), listJobs()])
        if (!mounted) return
        setSummary(s)
        setJobs(j.jobs)
      } catch (e) {
        console.error(e)
      } finally {
        if (mounted) setLoading(false)
      }
    }
    load()
    return () => { mounted = false }
  }, [])

  if (loading) return <div className="p-6">Loading...</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6 flex items-center gap-2">
        <Activity size={24} /> Benchmark Dashboard
      </h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard label="Total Jobs" value={summary.total_jobs} icon={BarChart3} color="bg-blue-50 text-blue-600" />
        <StatCard label="Completed" value={summary.completed_jobs} icon={CheckCircle2} color="bg-green-50 text-green-600" />
        <StatCard label="Running" value={summary.running_jobs} icon={Clock} color="bg-purple-50 text-purple-600" />
        <StatCard label="Failed" value={summary.failed_jobs} icon={AlertCircle} color="bg-red-50 text-red-600" />
      </div>
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr><th className="text-left px-4 py-3 font-medium">Job ID</th><th className="text-left px-4 py-3 font-medium">Format</th>
            <th className="text-left px-4 py-3 font-medium">Model</th><th className="text-left px-4 py-3 font-medium">Status</th>
            <th className="text-left px-4 py-3 font-medium">Result</th></tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.job_id} className="border-b border-gray-100 hover:bg-gray-50">
                <td className="px-4 py-3 font-mono text-xs">{job.job_id.slice(0, 8)}</td>
                <td className="px-4 py-3">{job.format}</td>
                <td className="px-4 py-3 truncate max-w-xs">{job.model_path}</td>
                <td className="px-4 py-3"><StatusBadge status={job.status} /></td>
                <td className="px-4 py-3">{job.result ? 'Done' : '-'}</td>
              </tr>
            ))}
            {jobs.length === 0 && (
              <tr><td colSpan={5} className="px-4 py-8 text-center text-gray-400">No jobs yet. Submit one from the Test page.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default DashboardPage
