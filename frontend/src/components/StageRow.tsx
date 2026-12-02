import { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, ChevronDown, Circle, MinusCircle, XCircle } from 'lucide-react'
import type { Stage } from '../api/types'
import { formatDuration, STAGE_LABELS } from '../lib/labels'
import { STAGE_HELP, STAGE_STATUS_HELP, type StageKey } from '../lib/helpText'
import { summarizeStageResult } from '../lib/stageSummary'
import Badge from '../ui/Badge'
import InfoTip from '../ui/InfoTip'
import Spinner from '../ui/Spinner'
import CheckList from './CheckList'
import FindingRow from './FindingRow'

export default function StageRow({
  stage,
  stepNumber,
  forceOpen,
}: {
  stage: Stage
  stepNumber: number
  forceOpen?: boolean
}) {
  const [open, setOpen] = useState(Boolean(forceOpen))

  useEffect(() => {
    if (forceOpen) setOpen(true)
  }, [forceOpen])

  useEffect(() => {
    const openForPrint = () => setOpen(true)
    window.addEventListener('beforeprint', openForPrint)
    return () => window.removeEventListener('beforeprint', openForPrint)
  }, [])

  const Icon =
    stage.status === 'running'
      ? Spinner
      : stage.status === 'passed'
        ? CheckCircle2
        : stage.status === 'flagged'
          ? AlertTriangle
          : stage.status === 'failed'
            ? XCircle
            : stage.status === 'skipped'
              ? MinusCircle
              : Circle

  const duration =
    stage.started_at && stage.finished_at
      ? formatDuration(new Date(stage.finished_at).getTime() - new Date(stage.started_at).getTime())
      : null

  const stageHelp = STAGE_HELP[stage.key as StageKey]
  const statusLook = STAGE_LABELS[stage.status]
  const statusHelp = STAGE_STATUS_HELP[stage.status]
  const summaryLine = summarizeStageResult(stage)

  return (
    <li className="border-b border-ink-200 last:border-0">
      <div className="flex flex-wrap items-start justify-between gap-2 px-3 py-3.5 sm:flex-nowrap sm:items-center">
        <div className="flex min-w-0 flex-1 items-start gap-3">
          <Icon
            size={20}
            aria-hidden="true"
            className={`mt-0.5 shrink-0 ${
              stage.status === 'running'
                ? 'text-brand-600 animate-spin'
                : stage.status === 'passed'
                  ? 'text-success-700'
                  : stage.status === 'flagged'
                    ? 'text-warn-700'
                    : stage.status === 'failed'
                      ? 'text-danger-700'
                      : 'text-ink-500'
            }`}
          />
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                aria-expanded={open}
                onClick={() => setOpen((value) => !value)}
                className="text-left font-bold text-ink-900 hover:text-brand-700"
              >
                <span className="mr-1.5 text-caption font-bold text-ink-600">{stepNumber}.</span>
                {stage.label}
              </button>
              {stageHelp && (
                <InfoTip
                  title={stage.label}
                  body={`What it checks: ${stageHelp.whatItChecks}`}
                  extra={`Why it matters: ${stageHelp.whyItMatters}`}
                />
              )}
            </div>
            <p
              className={`mt-1 text-small ${
                stage.status === 'running'
                  ? 'font-semibold text-brand-700'
                  : stage.status === 'failed'
                    ? 'font-semibold text-danger-700'
                    : stage.status === 'flagged'
                      ? 'font-semibold text-warn-700'
                      : 'text-ink-700'
              }`}
            >
              {summaryLine}
            </p>
            <p className="mt-0.5 text-caption text-ink-600">
              {stage.status === 'running'
                ? 'Running now'
                : stage.status === 'skipped'
                  ? 'Skipped'
                  : `${stage.checks.length} checks · ${stage.findings.length} findings${duration ? ` · ${duration}` : ''}`}
            </p>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-1.5 pl-8 sm:pl-0">
          <Badge tone={statusLook.tone}>{statusLook.label}</Badge>
          <InfoTip title={statusHelp.label} body={statusHelp.description} />
          <button
            type="button"
            aria-expanded={open}
            aria-label={open ? `Collapse details for ${stage.label}` : `Expand details for ${stage.label}`}
            onClick={() => setOpen((value) => !value)}
            className="flex size-8 items-center justify-center rounded-full text-ink-600 hover:bg-ink-100 hover:text-ink-900"
          >
            <ChevronDown
              size={16}
              aria-hidden="true"
              className={`transition-transform duration-150 ${open ? 'rotate-180' : ''}`}
            />
          </button>
        </div>
      </div>

      {open && (
        <div className="border-t border-ink-100 bg-ink-50/50 px-4 py-3.5">
          {stage.status === 'running' && stage.key === 'document_read' && (
            <p className="mb-3 text-small text-ink-700">
              Reading scanned documents with OCR can take up to 20 seconds.
            </p>
          )}
          <CheckList checks={stage.checks} />
          {stage.findings.map((finding, index) => (
            <FindingRow key={`${finding.code}-${index}`} finding={finding} />
          ))}
        </div>
      )}
    </li>
  )
}
