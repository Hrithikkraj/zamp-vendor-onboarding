# Pipeline API

All endpoints use JSON except the Server-Sent Events endpoint.

## POST /api/submissions/upload
Multipart upload with `payload` JSON, repeated `files`, and repeated `doc_types` in the same order.
Files must be PNG, JPEG or PDF by magic bytes, at most 10 MB each, and at most 6 files.

Returns 202:

```json
{"submission_id": 1, "run_id": 1}
```

## GET /api/documents/{document_id}/file
Serves the stored document only when its database path resolves inside `backend/uploads/`.

## POST /api/submissions
Accepts a `VendorSubmission` body. Every submitted field is optional.

Response, status 202:

```json
{"submission_id": 1, "run_id": 1}
```

## GET /api/runs/{run_id}
Returns the full run snapshot.

```json
{
  "run_id": 1,
  "submission_id": 1,
  "vendor": {"legal_name": "Example", "country": "IN"},
  "status": "finished",
  "started_at": "2026-12-01T12:00:00",
  "finished_at": "2026-12-01T12:00:06",
  "duration_ms": 6000,
  "stages": [],
  "decision": null,
  "messages": []
}
```

## GET /api/runs/{run_id}/events
Server-Sent Events, `text/event-stream`.

Event names:
- `snapshot`: the full run snapshot immediately when the stream starts.
- `stage_update`: one changed stage object.
- `run_finished`: the final snapshot.
- `timeout`: emitted after 120 seconds if the run never finishes.
`stage_update.data` is the full stage object, including `key`, `label`, `status`, timestamps, `checks`, `findings`, and `error`.

```text
event: snapshot
data: {"run_id":1}
```

## GET /api/demo/scenarios
Lists scenario keys, titles, descriptions and expected statuses.

## POST /api/demo/scenarios/{key}/run
Starts a demo submission. Unknown keys return 404.
The document scenarios include `doc_not_a_document`, a readable electricity bill uploaded where incorporation proof is declared.

## GET /api/demo/sample-vendor
Returns the seeded happy vendor submission without documents.

## GET /api/demo/sample-sets
Returns scenario folders and their filenames, grouped by document type.

## GET /api/demo/sample-sets/{key}/{filename}
Returns one known sample file. Unknown folders, filenames and traversal paths return 404.

## GET /api/runs
Lists newest runs. Supports `q` (case-insensitive substring of legal name), `status=approved|pending_vendor|pending_internal|rejected|processing`, `offset` (default 0) and `limit` (default 25, max 100).
Returns a plain JSON list and `X-Total-Count` containing the number of matching rows before pagination. Rows include `submitted_at` (ISO timestamp), `findings_by_severity` (`block`, `fix`, `review`, `info`), duration and pending state.

## GET /api/stats
Includes `total`, `approved`, `pending_vendor`, `pending_internal`, `rejected`, `processing`, `avg_duration_ms`, `approval_rate` (0–1, based on finished runs), and up to eight `top_finding_codes` with `code`, catalogue `title`, `severity` and `count`.

## GET /api/stats/timeline?days=14
Returns one entry per day for the last N days including today and zero-run days: `date`, `approved`, `pending`, `rejected`. `days` is 1–365.

## GET /api/stats/stages
Returns ordered pipeline stage averages over finished runs: `stage_key`, `label`, `avg_ms`, `runs`.

## GET /api/runs/{run_id}/report
Downloads `vendor-onboarding-run-{run_id}.json`, containing run metadata, the submitted payload, timestamped stage checks/findings, decision, messages and document metadata (no file bytes). Tax identifiers and account numbers are masked to their last four characters, including values in document extractions.

## GET /api/registries/summary
Returns reference-data counts for `tax_registry`, `existing_vendors`, `sanctions_list` and `bank_directory`.
