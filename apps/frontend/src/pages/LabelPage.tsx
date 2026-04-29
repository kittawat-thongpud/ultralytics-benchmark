import { Tag } from 'lucide-react'

function LabelPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 flex items-center gap-2">
        <Tag size={24} />
        Labeling Tool
      </h1>
      <p className="text-gray-600">
        Bounding box and class assignment labeling interface.
      </p>
    </div>
  )
}

export default LabelPage
