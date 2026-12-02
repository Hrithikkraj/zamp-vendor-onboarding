# Process map

## 1. intake
- Input: Vendor submission payload and uploaded document metadata.
- Checks: Accept the submission and assign a run.
- Outputs: A submission record and run identifier.
- Findings: No deterministic findings in Stage 3.

## 2. completeness
- Input: Submitted company, banking, tax and document data.
- Checks: Required fields and required document types are present.
- Outputs: Completeness result and missing-item findings.
- Findings: MISSING_FIELD, MISSING_DOCUMENT, INVALID_EMAIL.

## 3. document_read
- Input: Uploaded documents.
- Checks: Read document text and extract fields.
- Outputs: Extracted document fields.
- Findings: DOC_UNREADABLE, DOC_TYPE_UNRECOGNISED.

## 4. format_check
- Input: Tax IDs and bank codes for the declared country.
- Checks: Identifier formats and required country-specific structure.
- Outputs: Normalized identifiers and format findings.
- Findings: UNSUPPORTED_COUNTRY, TAX_ID_FORMAT_INVALID, TAX_ID_WRONG_COUNTRY, GSTIN_CHECKDIGIT_INVALID, PAN_FORMAT_INVALID, PAN_GSTIN_MISMATCH, BANK_CODE_INVALID, ACCOUNT_NUMBER_INVALID.

## 5. registry_lookup
- Input: Tax ID, legal name and registry records.
- Checks: Look up tax status and the related registration record.
- Outputs: Registry match result.
- Findings: TAX_ID_NOT_IN_REGISTRY, TAX_ID_CANCELLED, TAX_ID_SUSPENDED, REGISTRY_NAME_SIMILAR, REGISTRY_NAME_MISMATCH, REGISTRY_COUNTRY_MISMATCH.

## 6. cross_check
- Input: Submitted values and extracted document values.
- Checks: Names, tax identifiers, bank details and addresses agree.
- Outputs: Consistency result.
- Findings: BANK_NAME_SIMILAR, BANK_NAME_MISMATCH, IFSC_UNKNOWN_BANK, BANK_NAME_VS_IFSC_MISMATCH, DOC_WRONG_TYPE, DOC_NAME_MISMATCH, DOC_TAX_ID_MISMATCH, DOC_EXPIRED, ADDRESS_MISMATCH, BANK_PROOF_ACCOUNT_MISMATCH, BANK_PROOF_IFSC_MISMATCH, BANK_PROOF_HOLDER_MISMATCH.

## 7. risk_screen
- Input: Existing vendors and sanctions records.
- Checks: Duplicate bank use and sanctioned-party matches.
- Outputs: Risk findings.
- Findings: SANCTIONS_HIT, SANCTIONS_POSSIBLE, BANK_ACCOUNT_SHARED, DUPLICATE_VENDOR.

## 8. decision
- Input: All findings from prior stages.
- Checks: Apply the approved, pending and rejected decision rule.
- Outputs: Final status and `pending_on` when pending.
- Findings: No independent findings; it records deterministic vendor/internal messages.

## 9. communication
- Input: Final status, findings and vendor context.
- Checks: Prepare an accurate vendor-facing message.
- Outputs: Subject and message for the vendor.
- Findings: No independent findings; communication records the deterministic message drafts.
