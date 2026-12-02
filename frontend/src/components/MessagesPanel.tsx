import { useState } from 'react'
import type { Message } from '../api/types'
import Button from '../ui/Button'
import Card from '../ui/Card'
import Chip from '../ui/Chip'
import { useToast } from '../ui/useToast'
import { copyText } from '../lib/clipboard'

export default function MessagesPanel({ messages }: { messages: Message[] }) {
  const toast = useToast()
  const [tab, setTab] = useState<'vendor' | 'internal'>('vendor')
  const available = messages.filter((message) => message.audience === tab)
  const both = messages.some((message) => message.audience === 'internal')
  return (
    <Card>
      <div className="flex gap-2"><Chip selected={tab === 'vendor'} onClick={() => setTab('vendor')}>Vendor</Chip>{both && <Chip selected={tab === 'internal'} onClick={() => setTab('internal')}>Internal</Chip>}</div>
      {available.map((message, index) => (
        <article key={index} className="mt-4 rounded-card border border-ink-200 p-4">
          <p className="text-caption font-bold text-ink-600">Draft: not sent (review before sending)</p>
          <h3 className="mt-2 font-bold">{message.subject}</h3>
          <p className="mt-3 whitespace-pre-wrap text-small text-ink-700">{message.body}</p>
          <Button size="sm" variant="secondary" className="mt-4" onClick={async () => {
            const copied = await copyText(`${message.subject}\n\n${message.body}`)
            toast(copied ? { tone: 'success', message: 'Copied to clipboard' } : { tone: 'error', message: 'Could not copy message' })
          }}>Copy</Button>
        </article>
      ))}
    </Card>
  )
}
