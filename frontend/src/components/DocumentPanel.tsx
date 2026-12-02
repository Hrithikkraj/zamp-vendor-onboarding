import type { DocumentInfo } from '../api/types'
import { DOC_LABELS, formatDuration } from '../lib/labels'
import Card from '../ui/Card'

export default function DocumentPanel({ documents }: { documents: DocumentInfo[] }) {
  if (!documents.length) return <Card><h3 className="font-bold text-ink-900">Documents</h3><p className="mt-2 text-small text-ink-600">No documents submitted for this run. Upload documents on New submission to test PDF/OCR extraction.</p></Card>
  return (
    <Card>
      <h3 className="text-title-2 font-bold">Documents</h3>
      <div className="mt-3 space-y-3">
        {documents.map((document) => (
          <article key={document.id} className="rounded-card border border-ink-200 p-4">
            <p className="font-bold">{DOC_LABELS[document.doc_type] ?? document.doc_type}</p>
            <p className="mt-1 text-small text-ink-500">{document.filename}</p>
            <p className="mt-2 text-small">Detected: {document.detected_type ? (DOC_LABELS[document.detected_type] ?? document.detected_type) : 'Not recognised'}</p>
            {document.method && <p className="text-small">{document.method === 'ocr' ? 'OCR' : 'Text layer'} · {document.confidence === null ? 'No confidence' : `${Math.round(document.confidence * 100)}%`} · {formatDuration(document.elapsed_ms)}</p>}
            {document.extracted && <div className="mt-3 flex flex-wrap gap-2">
              {Object.entries(document.extracted).filter(([key]) => key !== 'detected_doc_type').map(([key, value]) => (
                <span key={key} className="rounded-full bg-ink-100 px-3 py-1 text-caption"><strong>{key}</strong>: {String(value)} <span className="text-ink-500">{document.field_sources?.[key] ?? 'rules'}</span></span>
              ))}
            </div>}
            <a className="link mt-3" href={`/api/documents/${document.id}/file`} target="_blank" rel="noopener noreferrer">Open file</a>
          </article>
        ))}
      </div>
    </Card>
  )
}
