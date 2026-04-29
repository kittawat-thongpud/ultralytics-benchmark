import type { BenchmarkJob } from '../core/types'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export interface SubmitRequest {
  model_path: string
  format: string
  dataset_path: string
  confidence_threshold?: number
  iou_threshold?: number
  batch_size?: number
}

export interface SubmitResponse {
  job_id: string
  status: string
}

export interface JobListResponse {
  jobs: BenchmarkJob[]
}

export interface SummaryResponse {
  total_jobs: number
  completed_jobs: number
  failed_jobs: number
  pending_jobs: number
  running_jobs: number
  average_inference_time_ms: number | null
  formats_tested: string[]
}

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

export async function submitBenchmark(body: SubmitRequest): Promise<SubmitResponse> {
  return fetchJson<SubmitResponse>('/benchmark/submit', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function getJobStatus(jobId: string): Promise<BenchmarkJob> {
  return fetchJson<BenchmarkJob>(`/benchmark/status/${jobId}`)
}

export async function listJobs(): Promise<JobListResponse> {
  return fetchJson<JobListResponse>('/benchmark/jobs')
}

export async function getSummary(): Promise<SummaryResponse> {
  return fetchJson<SummaryResponse>('/benchmark/summary')
}
