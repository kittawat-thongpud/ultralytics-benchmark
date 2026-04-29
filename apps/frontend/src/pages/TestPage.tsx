import { TestTube } from 'lucide-react'

function TestPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 flex items-center gap-2">
        <TestTube size={24} />
        Model Testing
      </h1>
      <p className="text-gray-600">
        Visual testing for ONNX, TorchScript, TensorRT, TFLite, and CoreML formats.
      </p>
    </div>
  )
}

export default TestPage
