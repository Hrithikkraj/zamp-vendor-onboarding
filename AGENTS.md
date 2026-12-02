# Project rules

- Read AGENTS.md and docs/ before every task.
- Never invent file names, function names, library APIs or package versions. Check that a file exists before importing it. For package versions, copy from the Airtel package.json / requirements.txt instead of guessing.
- Do only the stage asked for. Do not build ahead.
- One concern per file, small files, plain readable code, short comments that explain WHY.
- Rules (checks) are deterministic Python. The LLM is used ONLY for (a) reading documents into fields and (b) writing the vendor message. The LLM never makes the final decision.
- Every check returns a Finding with: code, severity, stage, field, message in plain English.
- After every task: run the tests and the app, and report the real output. Never say "done" without running it.
- Update docs/ROADMAP.md checkboxes at the end of each stage.

- Documents are read deterministically first. The LLM is only a fallback for fields rules could not find.
- Every LLM-returned value must be literally present in the document text after removing spaces, dashes and punctuation and uppercasing. Otherwise discard it.
- The LLM never makes decisions or overrides a rules-extracted value.
