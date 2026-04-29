import type { ChangeEvent, FormEvent } from 'react'
import { useState } from 'react'
import { TestTube, Send, CheckCircle2, AlertCircle } from 'lucide-react'
import { submitBenchmark } from '../services/api'

const FORMATS = ['onnx', 'torchscript', 'tensorrt', 'tflite', 'coreml']

function TestPage() {
  const [modelPath, setModelPath] = useState('')
  const [datasetPath, setDatasetPath] = useState('')
  const [format, setFormat] = useState('onnx')
  const [confidence, setConfidence] = useState(0.25)
  const [iou, setIou] = useState(0.45)
  const [batchSize, setBatchSize] = useState(1)
  const [result, setResult] = useState<{ job_id: string; status: string } | null>(null)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setError('')
    setResult(null)
    setSubmitting(true)
    try {
      const res = await submitBenchmark({
        model_path: modelPath,
        format,
        dataset_path: datasetPath,
        confidence_threshold: confidence,
        iou_threshold: iou,
        batch_size: batchSize,
      })
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Submit failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-xl">
      <h1 className="text-2xl font-bold mb-6 flex items-center gap-2">
        <TestTube size={24} /> Benchmark Testing
      </h1>
      <form onSubmit={handleSubmit} className="bg-white rounded-lg border border-gray-200 p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Model Path</label>
          <input type="text" value={modelPath} onChange={(e: ChangeEvent<HTMLInputElement>) => setModelPath(e.target.value)}
            placeholder="/path/to/yolo.pt" className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm" required />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Dataset Path</label>
          <input type="text" value={datasetPath} onChange={(e: ChangeEvent<HTMLInputElement>) => setDatasetPath(e.target.value)}
            placeholder="/path/to/data" className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm" required />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Format</label>
            <select value={format} onChange={(e: ChangeEvent<HTMLSelectElement>) => setFormat(e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm">
              {FORMATS.map((f: string) => <option key={f} value={f}>{f}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Batch Size</label>
            <input type="number" min={1} max={16} value={batchSize}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setBatchSize(Number(e.target.value))}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm" />
          </div>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Confidence</label>
            <input type="number" step={0.05} min={0} max={1} value={confidence}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setConfidence(Number(e.target.value))}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">IoU</label>
            <input type="number" step={0.05} min={0} max={1} value={iou}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setIou(Number(e.target.value))}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm" />
          </div>
        </div>
        <button type="submit" disabled={submitting}
          className="w-full bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700 disabled:opacity-50 flex items-center justify-center gap-2">
          <Send size={16} /> {submitting ? 'Submitting...' : 'Submit Benchmark'}
        </button>
      </form>
      {result && (
        <div className="mt-4 bg-green-50 border border-green-200 rounded-lg p-4 flex items-center gap-2">
          <CheckCircle2 size={18} className="text-green-600" />
          <span className="text-sm text-green-800">Job submitted: <code className="font-mono">{result.job_id}</code> ({result.status})</span>
        </div>
      )}
      {error && (
        <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-4 flex items-center gap-2">
          <AlertCircle size={18} className="text-red-600" />
          <span className="text-sm text-red-800">{error}</span>
        </div>
      )}
    </div>
  )
}

export default TestPage
