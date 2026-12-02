import { DOC_LABELS, SEVERITY_LABELS, STAGE_LABELS, STATUS_LABELS } from './labels'
import type { DecisionStatus, PendingOn, Severity, StageStatus } from '../api/types'
import type { Page } from './route'

export type StageKey =
  | 'intake'
  | 'completeness'
  | 'document_read'
  | 'format_check'
  | 'registry_lookup'
  | 'cross_check'
  | 'risk_screen'
  | 'decision'
  | 'communication'

export type StageHelp = {
  key: StageKey
  label: string
  shortSummary: string
  whatItChecks: string
  whyItMatters: string
  runningCaption: string
}

export const STAGE_ORDER: StageKey[] = [
  'intake',
  'completeness',
  'document_read',
  'format_check',
  'registry_lookup',
  'cross_check',
  'risk_screen',
  'decision',
  'communication',
]

export const STAGE_HELP: Record<StageKey, StageHelp> = {
  intake: {
    key: 'intake',
    label: 'Receive submission',
    shortSummary: 'Cleans spacing and casing on submitted vendor details.',
    whatItChecks: 'Standardizes company names, emails, tax IDs, and account numbers.',
    whyItMatters: 'Prevents false mismatches caused by extra spaces or lowercase letters.',
    runningCaption: 'Now cleaning and normalizing submitted vendor fields…',
  },
  completeness: {
    key: 'completeness',
    label: 'Check completeness',
    shortSummary: 'Verifies all required company, tax, bank, and document items are present.',
    whatItChecks: 'Confirms mandatory form fields, valid contact email, and required documents.',
    whyItMatters: 'Catches missing paperwork immediately so buyers do not chase half-filled forms.',
    runningCaption: 'Now checking that all required fields and documents are present…',
  },
  document_read: {
    key: 'document_read',
    label: 'Read documents',
    shortSummary: 'Extracts text and key fields from uploaded PDFs or scanned images.',
    whatItChecks: 'Reads PDF text or runs OCR on scans, detects document type, and pulls out names, tax IDs, and bank details.',
    whyItMatters: 'Lets the system verify what is actually printed on certificates and cheques.',
    runningCaption: 'Now reading uploaded PDFs and scans to extract key details…',
  },
  format_check: {
    key: 'format_check',
    label: 'Check formats',
    shortSummary: 'Validates tax ID and bank code structure for the vendor’s country.',
    whatItChecks: 'Checks GSTIN check digits, PAN, EIN, VAT, IFSC, routing numbers, sort codes, and account numbers.',
    whyItMatters: 'Catches typos or wrong-country tax IDs before looking up external registries.',
    runningCaption: 'Now checking tax ID and bank code format for the vendor’s country…',
  },
  registry_lookup: {
    key: 'registry_lookup',
    label: 'Verify tax registry',
    shortSummary: 'Looks up the vendor’s tax ID against government and bank directories.',
    whatItChecks: 'Verifies whether the tax registration is active, suspended, or cancelled, and compares the registered name.',
    whyItMatters: 'Stops payments to cancelled or unregistered businesses.',
    runningCaption: 'Now looking up the vendor’s tax registration in the registry…',
  },
  cross_check: {
    key: 'cross_check',
    label: 'Cross-check details',
    shortSummary: 'Compares submitted form details against extracted document values.',
    whatItChecks: 'Matches legal name, tax ID, address, bank code, account number, and document age across sources.',
    whyItMatters: 'Spots discrepancies between what the vendor typed and what their bank proof or tax certificate shows.',
    runningCaption: 'Now comparing form answers against extracted document details…',
  },
  risk_screen: {
    key: 'risk_screen',
    label: 'Screen risk',
    shortSummary: 'Checks sanctions lists and flags bank accounts shared across vendors.',
    whatItChecks: 'Screens legal names against sanctions watchlists and checks if the bank account belongs to another vendor.',
    whyItMatters: 'Protects against fraud, duplicate payouts, and regulatory violations.',
    runningCaption: 'Now screening against sanctions lists and duplicate bank accounts…',
  },
  decision: {
    key: 'decision',
    label: 'Make decision',
    shortSummary: 'Applies deterministic rules to decide Approved, Pending, or Rejected.',
    whatItChecks: 'Counts blocking, vendor-fix, and internal-review findings from all prior stages.',
    whyItMatters: 'Produces a consistent, auditable outcome without guesswork.',
    runningCaption: 'Now applying approval rules to all findings…',
  },
  communication: {
    key: 'communication',
    label: 'Prepare messages',
    shortSummary: 'Drafts plain-English next-step messages for the vendor and internal team.',
    whatItChecks: 'Generates a vendor-ready draft (and internal review notes when needed).',
    whyItMatters: 'Gives buyers an accurate, ready-to-send message without exposing internal fraud controls.',
    runningCaption: 'Now drafting vendor and internal summary messages…',
  },
}

export const STATUS_HELP: Record<
  DecisionStatus | 'processing' | 'errored' | 'pending_vendor' | 'pending_internal',
  { label: string; description: string }
> = {
  processing: {
    label: STATUS_LABELS.processing.label,
    description: 'Checks are currently running live. Results update automatically as each stage finishes.',
  },
  approved: {
    label: STATUS_LABELS.approved.label,
    description: 'All checks passed with no blockers or open issues. This vendor is cleared to onboard and be paid.',
  },
  pending: {
    label: STATUS_LABELS.pending.label,
    description: 'Onboarding is paused because either the vendor must fix an item or your team needs to review a flag.',
  },
  pending_vendor: {
    label: 'Pending: waiting on vendor',
    description: 'One or more fixable issues were found. Send the drafted message so the vendor can correct or re-upload.',
  },
  pending_internal: {
    label: 'Pending: internal review',
    description: 'A flag requires a human compliance or procurement check before deciding whether to approve.',
  },
  rejected: {
    label: STATUS_LABELS.rejected.label,
    description: 'A critical rule failed (such as a cancelled tax ID or sanctions match). Do not onboard or pay this vendor.',
  },
  errored: {
    label: STATUS_LABELS.errored.label,
    description: 'A technical error interrupted the run. Review the failed stage and retry.',
  },
}

export const SEVERITY_HELP: Record<
  Severity,
  {
    label: string
    summary: string
    forVendor: string
    forBuyer: string
  }
> = {
  block: {
    label: SEVERITY_LABELS.block.label,
    summary: 'Critical compliance or fraud risk. Automatically rejects the submission.',
    forVendor: 'Rejected without exposing internal fraud-check details.',
    forBuyer: 'Do not pay or activate this vendor unless compliance formally overrides.',
  },
  fix: {
    label: SEVERITY_LABELS.fix.label,
    summary: 'A missing, expired, unreadable, or mismatched detail the vendor can correct.',
    forVendor: 'Asked to supply the corrected field or a clearer/updated document.',
    forBuyer: 'Hold payment until the vendor resubmits and clears the item.',
  },
  review: {
    label: SEVERITY_LABELS.review.label,
    summary: 'Unusual pattern that needs human judgment (not automatically rejected).',
    forVendor: 'No action yet while your internal team checks the flag.',
    forBuyer: 'Review the internal note and verify before approving payment.',
  },
  info: {
    label: SEVERITY_LABELS.info.label,
    summary: 'Informational audit note that does not block or pause approval.',
    forVendor: 'No action needed.',
    forBuyer: 'Logged for your audit trail.',
  },
}

export const STAGE_STATUS_HELP: Record<StageStatus, { label: string; description: string }> = {
  pending: {
    label: STAGE_LABELS.pending.label,
    description: 'Waiting in queue for earlier stages to complete.',
  },
  running: {
    label: STAGE_LABELS.running.label,
    description: 'Currently executing checks in real time.',
  },
  passed: {
    label: STAGE_LABELS.passed.label,
    description: 'All checks in this stage succeeded with no issues.',
  },
  flagged: {
    label: STAGE_LABELS.flagged.label,
    description: 'Found at least one item requiring vendor correction or internal review.',
  },
  failed: {
    label: STAGE_LABELS.failed.label,
    description: 'Found a blocking compliance issue or encountered a processing error.',
  },
  skipped: {
    label: STAGE_LABELS.skipped.label,
    description: 'Not applicable for this vendor (for example, local registry checks for US/GB vendors).',
  },
}

export const PAGE_INTRO: Record<
  Page,
  {
    title: string
    whatIsThis: string
    whatCanIDo: string
  }
> = {
  dashboard: {
    title: 'Dashboard',
    whatIsThis: 'An overview of every vendor check run through the desk, including approval rates, bottlenecks, and recent activity.',
    whatCanIDo: 'Spot common rejection reasons, see which stage takes longest, or click any recent run to inspect its full decision.',
  },
  new: {
    title: 'New submission',
    whatIsThis: 'Submit a vendor’s details and documents. The desk checks them and returns Approved, Pending, or Rejected with reasons.',
    whatCanIDo: 'Launch a one-click demo scenario to watch the pipeline in action, or fill out the form to test your own vendor.',
  },
  run: {
    title: 'Live run',
    whatIsThis: 'A step-by-step live audit of one vendor submission moving through all 9 verification stages.',
    whatCanIDo: 'Watch each stage complete, read why the decision was made, inspect extracted document fields, and copy draft messages.',
  },
  vendors: {
    title: 'Vendors',
    whatIsThis: 'The searchable history of all vendor onboarding runs, past decisions, and open follow-ups.',
    whatCanIDo: 'Filter by outcome (Approved, Waiting on vendor, Internal review, Rejected), search by legal name, and open any run.',
  },
}

export const NAV_DESCRIPTIONS: Record<Page, string> = {
  dashboard: 'Metrics, trends & recent activity',
  new: 'Run a demo or submit a vendor',
  run: 'Watch the 9 checks & decision',
  vendors: 'Search all past submissions',
}

export const DASHBOARD_HELP = {
  kpis: {
    total: {
      title: 'Total runs',
      description: 'Total vendor submissions processed so far across all outcomes (Approved, Pending, Rejected, and Processing).',
    },
    approvalRate: {
      title: 'Approval rate',
      description: 'Percentage of finished runs that were Approved without needing vendor fixes, internal review, or rejection.',
    },
    waitingVendor: {
      title: 'Waiting on vendor',
      description: 'Runs paused as Pending because the vendor must fix missing details, expired proof, or mismatched documents.',
    },
    internalReview: {
      title: 'Internal review',
      description: 'Runs paused as Pending for your procurement or compliance team to inspect (e.g., suspended tax ID or shared bank account).',
    },
    rejected: {
      title: 'Rejected',
      description: 'Runs blocked automatically due to a critical issue such as a cancelled tax ID or a sanctions match.',
    },
    avgDuration: {
      title: 'Average processing time',
      description: 'Mean end-to-end time from submission intake to final message drafting across finished runs.',
    },
  },
  charts: {
    outcomes: {
      title: 'Outcomes, last 14 days',
      description: 'Daily stacked bar chart showing how many runs ended Approved (green), Pending (amber), or Rejected (red).',
    },
    topReasons: {
      title: 'Top reasons not approved',
      description: 'Most frequent findings across all runs, tagged by severity (Blocks approval, Vendor must fix, or Internal review).',
    },
    stageTiming: {
      title: 'Where the time goes',
      description: 'Average duration of each of the 9 pipeline stages. Document reading (OCR) typically takes the longest.',
    },
    referenceData: {
      title: 'Reference data',
      description: 'Counts of synthetic lookup records loaded in the local database: tax registry, existing vendors, sanctions list, and bank directory.',
    },
  },
}

export const FORM_FIELD_HELP = {
  tax_id_type: {
    label: 'Tax ID type',
    description: 'The tax registration system for the vendor’s country: GSTIN or PAN (India), EIN (US), or VAT (UK).',
  },
  tax_id: {
    label: 'Tax ID',
    description: 'Official tax number checked for format/check-digit accuracy and looked up in the tax registry (e.g., 15-character GSTIN).',
  },
  pan: {
    label: 'PAN',
    description: '10-character Indian Permanent Account Number. Characters 3–12 of an Indian GSTIN must match the vendor’s PAN.',
  },
  bank_account_holder: {
    label: 'Bank account holder',
    description: 'Legal name on the bank account. Small suffix differences like "Pvt Ltd" vs "Private Limited" pass; unrelated names are flagged.',
  },
  bank_name: {
    label: 'Bank name',
    description: 'Name of the vendor’s bank, checked against the bank directory and the bank code prefix (such as IFSC).',
  },
  account_number: {
    label: 'Account number',
    description: 'Checked for valid digits, matched against the uploaded bank proof, and screened to see if another vendor already uses it.',
  },
  bank_code: {
    label: 'Bank code',
    description: 'Country routing identifier: 11-character IFSC (India), 9-digit routing number (US), or 6-digit sort code (UK).',
  },
  tax_certificate: {
    label: DOC_LABELS.tax_certificate,
    description: 'Official tax registration document. The system reads the legal name, tax ID, and address from it to verify against the form.',
  },
  bank_proof: {
    label: DOC_LABELS.bank_proof,
    description: 'Cancelled cheque or bank letter dated within 90 days. Used to verify account holder name, account number, and bank code.',
  },
  incorporation_proof: {
    label: DOC_LABELS.incorporation_proof,
    description: 'Certificate of incorporation or business registration (not required for sole proprietorships).',
  },
}

export type ScenarioInsight = {
  special: string
  caughtAt: string
  recommendedOrder?: number
}

export const SCENARIO_INSIGHTS: Record<string, ScenarioInsight> = {
  happy: {
    special: 'Complete, consistent Indian vendor with matching tax ID, bank proof, and active registry status.',
    caughtAt: 'All 9 stages pass cleanly → Approved',
    recommendedOrder: 1,
  },
  'bank-holder-suffix-pass': {
    special: 'Uses "Pvt Ltd" on the bank account vs "Private Limited" on the form to prove smart name tolerance.',
    caughtAt: 'Normalized & accepted at Cross-check → Approved',
    recommendedOrder: 2,
  },
  'bank-mismatch': {
    special: 'Bank account holder name belongs to a completely different business.',
    caughtAt: 'Name on bank proof ≠ submitted legal name → caught at Cross-check',
    recommendedOrder: 3,
  },
  'empty-submission': {
    special: 'Blank submission with missing required fields and documents.',
    caughtAt: 'Missing fields & documents → caught at Check completeness',
  },
  'wrong-country-ein': {
    special: 'Submits a US-style EIN (12-3456789) while declaring India as the country.',
    caughtAt: 'Wrong tax ID format for country → caught at Check formats',
  },
  'broken-gstin': {
    special: '15-character GSTIN whose final check digit has been altered.',
    caughtAt: 'Invalid GSTIN checksum → caught at Check formats',
  },
  'cancelled-gstin': {
    special: 'Tax registration is marked Cancelled in the government registry.',
    caughtAt: 'Cancelled tax status → blocked at Verify tax registry',
    recommendedOrder: 5,
  },
  'suspended-gstin': {
    special: 'Tax registration is marked Suspended in the registry.',
    caughtAt: 'Suspended tax status → flagged at Verify tax registry',
  },
  'unknown-gstin': {
    special: 'Valid GSTIN checksum, but the ID does not appear in the tax registry.',
    caughtAt: 'Unregistered tax ID → flagged at Verify tax registry',
  },
  'sanctions-hit': {
    special: 'Vendor legal name matches an entry on the sanctions watchlist.',
    caughtAt: 'Watchlist match → blocked at Screen risk',
    recommendedOrder: 6,
  },
  'shared-bank': {
    special: 'Bank account number is already registered to a different existing vendor.',
    caughtAt: 'Duplicate bank account → flagged at Screen risk',
  },
  'expired-bank-proof': {
    special: 'Bank letter/cheque date is older than the 90-day freshness limit.',
    caughtAt: 'Document older than 90 days → caught at Cross-check',
  },
  proprietorship: {
    special: 'Sole proprietorship entity, which does not require incorporation proof.',
    caughtAt: 'Rule exception honored at Check completeness → Approved',
  },
  'us-vendor': {
    special: 'US company with EIN and routing number; local Indian registry checks are skipped.',
    caughtAt: 'Format-checked at Check formats, registry skipped → Approved',
  },
  'cancelled-plus-missing': {
    special: 'Combines a missing address with a cancelled GSTIN to show multiple findings together.',
    caughtAt: 'Missing field at Check completeness + Cancelled ID at Verify tax registry',
  },
  'document-tax-mismatch': {
    special: 'Tax ID extracted from the certificate differs from the tax ID typed on the form.',
    caughtAt: 'Certificate tax ID ≠ form tax ID → caught at Cross-check',
  },
  doc_pdf_clean: {
    special: 'Real multi-document PDF upload using fast text-layer extraction.',
    caughtAt: 'Extracted at Read documents, all 9 stages pass → Approved',
  },
  doc_scan_rotated: {
    special: 'Scanned image documents including a rotated scan, showcasing OCR orientation recovery.',
    caughtAt: 'Rotated scan recovered at Read documents → Approved',
    recommendedOrder: 4,
  },
  doc_wrong_type: {
    special: 'A cancelled cheque was uploaded in the tax certificate slot.',
    caughtAt: 'Detected type ≠ declared slot → caught at Cross-check',
  },
  doc_cheque_account_differs: {
    special: 'OCR reads an account number on the cheque that differs from the form.',
    caughtAt: 'Cheque account ≠ form account → caught at Cross-check',
  },
  doc_expired_cert: {
    special: 'Real PDF tax certificate whose validity date has expired.',
    caughtAt: 'Expired certificate date → caught at Cross-check',
  },
  doc_unreadable: {
    special: 'Heavily blurred bank proof image that cannot be reliably read.',
    caughtAt: 'Low-confidence / unreadable text → caught at Read documents',
  },
  doc_other_company: {
    special: 'Uploaded tax certificate belongs to a different company name.',
    caughtAt: 'Certificate legal name ≠ form name → caught at Cross-check',
  },
  doc_not_a_document: {
    special: 'An electricity bill uploaded instead of incorporation proof.',
    caughtAt: 'Unrecognised document type → caught at Read documents',
  },
}

export const RECOMMENDED_DEMO_KEYS = [
  'happy',
  'bank-holder-suffix-pass',
  'bank-mismatch',
  'doc_scan_rotated',
  'cancelled-gstin',
  'sanctions-hit',
] as const

/**
 * Thresholds mirror backend/app/rules/thresholds.py:
 * NAME_MATCH = 0.90, NAME_SIMILAR = 0.75, SANCTIONS_MATCH = 0.88, DOC_MAX_AGE_DAYS = 90
 */
export const RULE_THRESHOLDS = {
  nameMatch: 0.9,
  nameSimilar: 0.75,
  sanctionsMatch: 0.88,
  docMaxAgeDays: 90,
} as const

export const GLOSSARY_ITEMS: { term: string; definition: string }[] = [
  {
    term: 'Tax ID (GSTIN, PAN, EIN, VAT)',
    definition:
      'Government-issued tax registration number. India uses 15-character GSTIN and 10-character PAN; the US uses EIN (NN-NNNNNNN); the UK uses VAT (GB + 9 digits).',
  },
  {
    term: 'Bank proof',
    definition:
      'A cancelled cheque or bank letter (dated within the last 90 days) showing the vendor’s account holder name, account number, and bank code.',
  },
  {
    term: 'Cross-check',
    definition:
      'Comparing what the vendor typed in the submission form against what the system extracted from their uploaded documents and bank directory.',
  },
  {
    term: 'Sanctions screen',
    definition:
      'Checking the vendor’s legal name against restricted/sanctioned party watchlists to prevent unlawful or high-risk onboarding.',
  },
  {
    term: 'Fuzzy name match',
    definition:
      `Comparing company names by similarity score rather than exact character match. Scores ≥ ${Math.round(RULE_THRESHOLDS.nameMatch * 100)}% count as a match; ${Math.round(RULE_THRESHOLDS.nameSimilar * 100)}–${Math.round(RULE_THRESHOLDS.nameMatch * 100) - 1}% trigger an internal review.`,
  },
  {
    term: 'Tolerance (company suffixes)',
    definition:
      'Safe normalization that treats legal suffixes like "Pvt Ltd" and "Private Limited" as equivalent so genuine vendors are not falsely flagged.',
  },
]

export const DECISION_RULES_HELP: {
  status: DecisionStatus | 'pending_internal'
  label: string
  rule: string
  outcome: string
}[] = [
  {
    status: 'approved',
    label: 'Approved',
    rule: 'Zero "Blocks approval", zero "Vendor must fix", and zero "Internal review" findings.',
    outcome: 'Vendor is ready to onboard and can be paid.',
  },
  {
    status: 'pending',
    label: 'Pending — Waiting on vendor',
    rule: 'No blocking issues, and at least one "Vendor must fix" finding (e.g., missing doc, expired proof, mismatched cheque).',
    outcome: 'Hold payment and send the drafted vendor message requesting corrections.',
  },
  {
    status: 'pending_internal',
    label: 'Pending — Internal review',
    rule: 'No blocking or vendor-fix issues, and at least one "Internal review" finding (e.g., unregistered/suspended tax ID, shared bank account).',
    outcome: 'Procurement or compliance team reviews the internal note before deciding.',
  },
  {
    status: 'rejected',
    label: 'Rejected',
    rule: `Any "Blocks approval" finding (e.g., cancelled tax registration or sanctions match ≥ ${Math.round(RULE_THRESHOLDS.sanctionsMatch * 100)}%).`,
    outcome: 'Do not pay. Vendor receives a generic rejection notice that hides internal fraud controls.',
  },
]

export const KEYBOARD_SHORTCUTS: { keys: string; description: string }[] = [
  { keys: '?', description: 'Open or close the Help & Glossary drawer' },
  { keys: 'Esc', description: 'Close the Help drawer, guided tour, or open info tooltip' },
  { keys: '← / →', description: 'Move between guided tour steps or radio tabs' },
  { keys: 'Tab / Enter', description: 'Navigate controls and expand or collapse pipeline stages' },
]

export function decisionNextStep(status: DecisionStatus, pendingOn: PendingOn | null, vendorActions: string[]): string {
  if (status === 'approved') {
    return 'What happens next: Approved — this vendor can be onboarded and paid.'
  }
  if (status === 'pending' && pendingOn === 'vendor') {
    const firstAction = vendorActions[0]
    return firstAction
      ? `What happens next: Pending — vendor has been asked to resolve: ${firstAction} (see vendor message draft).`
      : 'What happens next: Pending — vendor has been asked to fix the listed items (see vendor message draft).'
  }
  if (status === 'pending') {
    return 'What happens next: Pending — your internal team must review the flagged items before approving payment.'
  }
  return 'What happens next: Rejected — do not pay or onboard this vendor. Review the blocking reason below.'
}
