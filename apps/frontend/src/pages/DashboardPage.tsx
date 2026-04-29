import { Activity } from 'lucide-react'

function DashboardPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 flex items-center gap-2">
        <Activity size={24} />
        Benchmark Dashboard
      </h1>
      <p className="text-gray-600">
        Data summarization and benchmark history will be displayed here.
      </p>
    </div>
  )
}

export default DashboardPage
