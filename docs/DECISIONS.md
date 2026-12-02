# Decision assumptions

- Statuses: approved | pending | rejected. A pending submission also has pending_on = "vendor" (they can fix it) or "internal" (our team must review).
- Finding severities: block (leads to rejected), fix (vendor must correct, leads to pending/vendor), review (our team must look, leads to pending/internal), info (just recorded).
- Decision rule: any block => rejected. Else any fix or review => pending (pending_on = vendor if any fix exists, otherwise internal). Else approved.
- Countries supported: IN (full checks), US and GB (format checks only).
- Tax IDs: IN = GSTIN (15 chars with check digit) and PAN; US = EIN (NN-NNNNNNN); GB = VAT (GB + 9 digits).
- Bank codes: IN = IFSC (4 letters, 0, 6 alphanumerics); US = 9 digit routing number; GB = 6 digit sort code.
- Required documents: tax registration certificate, cancelled cheque or bank letter, company incorporation or business registration proof.
- All data is synthetic. Registries are mock CSV files.
- Edge cases to be built in later stages (do not build now): (1) bank account holder name differs from legal name, with a "Pvt Ltd" vs "Private Limited" style variation that must PASS and a real mismatch that must NOT; (2) bank account already used by a different existing vendor (fraud signal); (3) tax ID format valid but wrong for the claimed country, or GSTIN not Active in the registry; (4) a vendor resubmits after a pending result and the system compares with the previous run.

Severity reasoning: Cancelled tax registrations are a block because a cancelled registration is not credible for onboarding. A valid-check-digit GSTIN not found in the registry is a review because the ID is well formed but its registration cannot be confirmed. A shared bank account is a review because it may indicate fraud or a legitimate group-company arrangement and needs a human. A bank name mismatch is a fix because the vendor can supply correct proof or clarify the account holder. US and GB registry stages are skipped because Stage 2 has mock registries for no other country; their checks are limited to formats.
Seed registry counts: tax_registry = 18, existing_vendors = 12, sanctions_list = 5, bank_directory = 8.
- Rejected vendor messages are generic and do not reveal finding codes or controls. Internal notes contain the review details. This prevents a possible fraudster from learning which check caught them.

- Document reading is deterministic first: rules extract fields before an LLM fallback runs.
- The LLM may fill only a rules-missing key field; every suggested value must be grounded in the document text after spaces, dashes and punctuation are removed and text is uppercased. Ungrounded values are ignored.
- The LLM never decides approval, pending or rejection and never overrides a rules-extracted value.
- A bank proof with an account number, IFSC or account holder that differs from the form is a vendor fix because the vendor can upload a matching cancelled cheque or bank letter.
- A readable file that cannot be recognised as the declared document type is a vendor fix, not a silent pass, because the vendor can upload the correct document instead.

- Hash routing is used for the Stage 5 UI instead of a router library. It keeps navigation shareable and refreshable, including `#/run/12`, with no server route changes.
- Vendor-facing messages are drafts only in this demo. A human reviews them before sending; no email or external notification is generated.
