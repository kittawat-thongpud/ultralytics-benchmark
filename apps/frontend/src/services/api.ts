const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${response.statusText}`)
  }
  return response.json() as Promise<T>
}

export async function submitBenchmark(body: Record<string, unknown>) {
  return fetchJson<{ job_id: string; status: string }>('/benchmark/submit', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function getJobStatus(jobId: string) {
  return fetchJson<{
    job_id: string
    status: string
    result?: Record<string, unknown>
  }>(`/benchmark/status/${jobId}`)
}

export async function listJobs() {
  return fetchJson<{ jobs: Array<Record<string, unknown>> }>('/benchmark/jobs')
}
