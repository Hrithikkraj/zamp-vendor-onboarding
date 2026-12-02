import type { Finding, Severity, Stage } from '../api/types'
import { STAGE_HELP, type StageKey } from './helpText'

export type SeverityGroup = {
  severity: Severity
  findings: { stageLabel: string; finding: Finding }[]
}

const SEVERITY_ORDER: Severity[] = ['block', 'fix', 'review', 'info']

export function summarizeStageResult(stage: Stage): string {
  const key = stage.key as StageKey
  const help = STAGE_HELP[key]

  if (stage.status === 'running') {
    return help?.runningCaption ?? 'Running checks…'
  }
  if (stage.status === 'pending') {
    return 'Waiting for earlier stages to finish.'
  }
  if (stage.status === 'skipped') {
    const detail = stage.checks[0]?.detail
    return detail ? `Skipped: ${detail}` : 'Skipped: not required for this submission.'
  }

  if (stage.error) {
    return `Failed: ${stage.error}`
  }

  const issueCount = stage.findings.filter((f) => f.severity !== 'info').length
  if (stage.status === 'failed' || stage.findings.some((f) => f.severity === 'block')) {
    const top = stage.findings.find((f) => f.severity === 'block') ?? stage.findings[0]
    return top ? `Blocked: ${top.message}` : 'Failed: blocking issue detected.'
  }

  if (stage.status === 'flagged' || issueCount > 0) {
    const top = stage.findings.find((f) => f.severity !== 'info') ?? stage.findings[0]
    if (stage.findings.length === 1 && top) {
      return `Flagged: ${top.message}`
    }
    return `Needs attention: ${stage.findings.length} finding${stage.findings.length === 1 ? '' : 's'} — ${top?.message ?? 'review details below.'}`
  }

  if (stage.checks.length > 0) {
    const firstDetail = stage.checks[0]?.detail
    if (stage.checks.length === 1 && firstDetail) {
      return `Passed: ${firstDetail}`
    }
    return `Passed: all ${stage.checks.length} checks cleared (${firstDetail}).`
  }

  return help ? `Passed: ${help.shortSummary}` : 'Passed with no issues.'
}

export function groupFindingsBySeverity(stages: Stage[]): SeverityGroup[] {
  const buckets = new Map<Severity, { stageLabel: string; finding: Finding }[]>()
  for (const sev of SEVERITY_ORDER) {
    buckets.set(sev, [])
  }
  for (const stage of stages) {
    for (const finding of stage.findings) {
      const list = buckets.get(finding.severity)
      if (list) {
        list.push({ stageLabel: stage.label, finding })
      }
    }
  }
  return SEVERITY_ORDER
    .map((severity) => ({ severity, findings: buckets.get(severity) ?? [] }))
    .filter((group) => group.findings.length > 0)
}
