export type ModelFormat = 'onnx' | 'torchscript' | 'tensorrt' | 'tflite' | 'coreml'

export interface BenchmarkJob {
  job_id: string
  model_path: string
  format: ModelFormat
  dataset_path: string
  confidence_threshold?: number
  iou_threshold?: number
  batch_size?: number
  status: 'pending' | 'queued' | 'running' | 'completed' | 'failed'
  created_at: string
  started_at?: string
  completed_at?: string
  result?: Record<string, unknown>
  error_message?: string
}
