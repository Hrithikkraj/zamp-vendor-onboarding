import { useEffect, useRef, useState } from 'react'
import { getRun } from '../api/client'
import { openRunStream } from '../api/stream'
import type { Run } from '../api/types'
import { applyRunFinished, applySnapshot, applyStageUpdate } from '../lib/runReducer'

export function useRunStream(runId: number | undefined) {
  const [run, setRun] = useState<Run | null>(null)
  const [connection, setConnection] = useState<'connecting' | 'live' | 'polling' | 'done' | 'error'>('connecting')
  const [elapsedMs, setElapsedMs] = useState(0)
  const closeRef = useRef<(() => void) | null>(null)

  useEffect(() => {
    if (!runId) return
    let disposed = false
    let poll: number | undefined
    closeRef.current?.()

    async function start() {
      setConnection('connecting')
      try {
        const snapshot = await getRun(runId!)
        if (disposed) return
        setRun((current) => applySnapshot(current, snapshot))
        if (snapshot.status === 'finished' || snapshot.status === 'errored') {
          setConnection('done')
          return
        }
        closeRef.current = openRunStream(runId!, {
          snapshot: (value) => setRun((current) => applySnapshot(current, value)),
          stageUpdate: (stage) => setRun((current) => applyStageUpdate(current, stage)),
          runFinished: (value) => {
            setRun((current) => applyRunFinished(current, value))
            setConnection('done')
            closeRef.current?.()
          },
          timeout: () => setConnection('polling'),
          error: () => {
            closeRef.current?.()
            setConnection('polling')
          },
        })
        setConnection('live')
        poll = window.setInterval(async () => {
          try {
            const value = await getRun(runId!)
            setRun((current) => applySnapshot(current, value))
            if (value.status === 'finished' || value.status === 'errored') {
              setConnection('done')
              if (poll) window.clearInterval(poll)
            }
          } catch {
            setConnection('error')
          }
        }, 1000)
      } catch {
        setConnection('error')
      }
    }
    start()
    return () => {
      disposed = true
      closeRef.current?.()
      if (poll) window.clearInterval(poll)
    }
  }, [runId])

  useEffect(() => {
    if (!run) return
    if (run.status === 'finished' || run.status === 'errored') {
      setElapsedMs(run.duration_ms)
      return
    }
    const started = run.started_at ? new Date(run.started_at).getTime() : Date.now()
    const tick = () => setElapsedMs(Date.now() - started)
    tick()
    const timer = window.setInterval(tick, 1000)
    return () => window.clearInterval(timer)
  }, [run])

  return { run, connection, elapsedMs }
}
