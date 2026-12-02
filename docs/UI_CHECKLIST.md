# Manual UI Check List

1. Run the happy scenario.
   - Expected: 9 stages progress, the final decision is Approved, and a vendor message is drafted.
2. Run the cancelled GSTIN scenario.
   - Expected: Rejected, the vendor message is generic, and the internal note lists the cancellation reason.
3. Run doc_scan_rotated.
   - Expected: document_read shows a live counter and 3 document cards with detected fields.
4. Submit an empty form.
   - Expected: the run remains usable and ends Pending with missing-field findings, with no crash.
5. Fill the sample vendor, load doc_cheque_account_differs, and submit.
   - Expected: Pending/vendor with BANK_PROOF_ACCOUNT_MISMATCH.
6. Refresh the page in the middle of a run.
   - Expected: the snapshot reloads and live updates continue.
7. Stop the backend and reload.
   - Expected: an error banner appears with a Retry action.
8. Use only the keyboard.
   - Expected: the form can be submitted and stage rows can expand.

9. Open the Dashboard.
   - Expected: KPIs, outcomes chart, top reasons, stage timing and recent runs are visible.
10. Filter and search Vendors.
   - Expected: outcome chips and debounced search update the table, with pagination and exact submitted times.
11. Open a run and choose Audit trail.
   - Expected: run start, stage start/finish and run finish events are listed in order.
12. Download a report and print a finished run.
   - Expected: the report is JSON and Print hides navigation/buttons and expands the run content.
13. Open Vendors at a narrow viewport and use only the keyboard.
   - Expected: history rows become readable cards, outcome filters expose their selected state, and vendor links remain keyboard reachable.
