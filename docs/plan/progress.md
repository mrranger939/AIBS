# AIBS — Plan, Milestones & Progress

## How to use this document

Use this as the execution tracker. Update statuses, decisions, and acceptance results as work progresses. Do not mark a milestone complete until its acceptance criteria have been tested.

**Status values:** `NOT STARTED` · `IN PROGRESS` · `BLOCKED` · `DONE`

## Current status

- Overall: **NOT STARTED**
- Current milestone: **M0 — Foundation & packaging feasibility**
- AI model selection: **DEFERRED** — dedicated benchmark on the HP Victus

### Development machine

- HP Victus 15-fa2382TX
- 24 GB DDR5 RAM
- NVIDIA RTX 4050 with 6 GB VRAM
- Windows
- Python 3.12 and Node.js 24 available in the development setup

Benchmark the model on this actual machine. Previous local-model experiments showed that model size, context length, memory pressure, and stability matter. Do not assume a previously tested model is currently installed or is the best choice.

---

## M0 — Foundation & packaging feasibility

**Status: NOT STARTED**

**Goal:** Prove the application shape and highest-risk desktop packaging assumptions before building substantial features.

### Work items

- [ ] Create the monorepo and initial documentation.
- [ ] Create Next.js + TypeScript frontend.
- [ ] Add MUI and establish a restrained design system.
- [ ] Create FastAPI backend with a health endpoint.
- [ ] Establish typed API contracts between frontend and backend.
- [ ] Implement a minimal vault-location/configuration service.
- [ ] Verify frontend-to-local-backend communication.
- [ ] Spike the Tauri desktop shell.
- [ ] Test Next.js static/desktop build compatibility.
- [ ] Package a minimal Python API sidecar.
- [ ] Test sidecar startup, shutdown, crash handling, and port allocation.
- [ ] Test vault file access through the desktop application.
- [ ] Build a Windows installer spike.
- [ ] Test on a clean Windows environment without developer tools.

### Acceptance criteria

- [ ] Frontend launches and communicates with the local API.
- [ ] Backend can create and read a test vault.
- [ ] Desktop shell can launch and stop the backend reliably.
- [ ] No Node.js or Python installation is required on the clean test machine.
- [ ] Packaging limitations and final approach are documented.

**Exit deliverable:** Running desktop proof of concept and documented packaging decision.

---

## M1 — Statement ingestion

**Status: NOT STARTED**

**Goal:** Reliably import statement files without losing original evidence.

### Work items

- [ ] Define versioned import manifest.
- [ ] Define versioned transaction schema.
- [ ] Preserve original PDF/CSV/XLSX files unchanged.
- [ ] Implement CSV ingestion.
- [ ] Implement XLSX ingestion.
- [ ] Implement digital PDF text/table extraction.
- [ ] Detect scanned/image-only PDFs and report OCR requirement.
- [ ] Add column mapping for varying CSV/XLSX layouts.
- [ ] Normalize dates, value dates, narration, debit, credit, balance, and references.
- [ ] Preserve raw extracted values alongside normalized values.
- [ ] Record source page/row and extraction provenance.
- [ ] Add validation and import error reporting.
- [ ] Make import processing resumable and idempotent.
- [ ] Create synthetic fixtures for multiple Indian statement formats.
- [ ] Add import review UI and extraction issue states.

### Acceptance criteria

- [ ] Every transaction can be traced to its source import and row/page where available.
- [ ] Raw narration and source values are preserved.
- [ ] Invalid or ambiguous rows are surfaced, not silently dropped.
- [ ] Re-importing the same file does not create uncontrolled duplicate data.
- [ ] Import failures can be understood and safely retried.

**Exit deliverable:** Reliable ingestion for digital PDF, CSV, and XLSX statements.

---

## M2 — Financial engine & reconciliation

**Status: NOT STARTED**

**Goal:** Establish a tested deterministic financial core before adding AI.

### Work items

- [ ] Implement money handling with `Decimal` or integer minor units.
- [ ] Normalize debit/credit conventions without losing original columns.
- [ ] Extract or accept opening and closing balances.
- [ ] Calculate expected closing balance.
- [ ] Validate running balances when available.
- [ ] Represent matched, mismatched, incomplete, and needs-review states.
- [ ] Add deterministic transaction categorization rules.
- [ ] Add editable categories.
- [ ] Add merchant normalization rules.
- [ ] Support explicit user corrections and reusable rules.
- [ ] Handle refunds, reversals, transfers, fees, and interest cautiously.
- [ ] Detect duplicate/overlapping import candidates without deleting source records.
- [ ] Calculate monthly totals and category/merchant summaries.
- [ ] Add period comparisons and large/recurring transaction candidates.
- [ ] Add golden-file tests for financial calculations.

### Acceptance criteria

- [ ] All money calculations avoid binary floating point.
- [ ] Known test statements reconcile to expected results.
- [ ] Mismatches and incomplete data remain visible.
- [ ] Duplicate candidates retain their original source records.
- [ ] Totals are deterministic and independently testable.
- [ ] No LLM is required for numeric calculations.

**Exit deliverable:** Trusted financial engine with reconciliation and automated tests.

---

## M3 — Dashboard & transaction explorer

**Status: NOT STARTED**

**Goal:** Make AIBS useful as a financial workspace without AI.

### Work items

- [ ] Build account overview.
- [ ] Build transaction grid with search, sort, filters, and pagination.
- [ ] Add date/month, category, debit/credit, amount, merchant, and import filters.
- [ ] Build transaction detail view.
- [ ] Show original narration and normalized merchant/description.
- [ ] Show source import and source page/row provenance.
- [ ] Build import list and import detail/review screens.
- [ ] Build reconciliation view.
- [ ] Build monthly analysis.
- [ ] Build category and merchant breakdowns.
- [ ] Build month-to-month comparison.
- [ ] Add review queues for uncertain extraction, categorization, and duplicate candidates.
- [ ] Add loading, empty, partial-data, and error states.
- [ ] Validate displayed figures against financial-engine outputs.

### Acceptance criteria

- [ ] User can explore and filter the consolidated transaction history.
- [ ] A transaction can be traced back to its source.
- [ ] Account and import summaries agree with deterministic engine results.
- [ ] Core workflows work with Ollama stopped or not installed.

**Exit deliverable:** Complete non-AI financial workspace for the initial single-account scope.

---

## M4 — Persistent vault & workspace lifecycle

**Status: NOT STARTED**

**Goal:** Make the workspace durable, portable, inspectable, and recoverable.

### Work items

- [ ] Implement the vault directory structure.
- [ ] Add schema versions and migrations.
- [ ] Persist imports, transactions, analysis, categories, and rules.
- [ ] Persist user corrections and review decisions.
- [ ] Persist contextual conversation threads.
- [ ] Persist global conversation threads.
- [ ] Add durable workspace memory separate from conversation history.
- [ ] Add saved findings.
- [ ] Add inspect/edit memory UI.
- [ ] Implement atomic writes and integrity checks.
- [ ] Add backup and restore.
- [ ] Add vault relocation/open-existing-vault flow.
- [ ] Test restart and interrupted-write recovery.
- [ ] Decide whether transient DuckDB or another rebuildable index is justified.

### Acceptance criteria

- [ ] Data survives application restarts.
- [ ] Existing vault can be reopened.
- [ ] Vault can be moved and reopened at another location.
- [ ] Backup can be restored and validated.
- [ ] Memory is editable and distinct from chat history.
- [ ] Derived indexes can be rebuilt from source-of-truth files.

**Exit deliverable:** Persistent local workspace with backup/restore and recovery.

---

## M5 — Local AI & finance copilot

**Status: NOT STARTED**  
**Model selection: DEFERRED until benchmark work in this milestone.**

**Goal:** Add useful, grounded local AI without compromising financial correctness or privacy.

### M5.1 — Benchmark local models on the HP Victus

- [ ] Verify current Ollama installation and runtime behavior.
- [ ] Create a fixed evaluation set using synthetic financial data.
- [ ] Test candidate models for structured output and tool calling.
- [ ] Test multi-step questions requiring deterministic financial tools.
- [ ] Test contextual scope adherence and historical comparisons.
- [ ] Measure response latency and throughput.
- [ ] Measure RAM, VRAM, swap, and sustained-session stability.
- [ ] Test practical context sizes, not just advertised maximums.
- [ ] Compare quality, speed, and resource use.
- [ ] Select a default model and document alternatives.
- [ ] Keep model configuration replaceable.

### M5.2 — AI runtime and tool layer

- [ ] Add Ollama availability and model-status checks.
- [ ] Add model configuration and connection settings.
- [ ] Implement allowlisted financial tools.
- [ ] Validate tool arguments and limit result sizes.
- [ ] Return structured results with transaction/import references.
- [ ] Ensure arithmetic and financial summaries come from deterministic services.
- [ ] Add timeout, cancellation, and model-unavailable behavior.
- [ ] Prevent arbitrary shell, SQL, Python, or unrestricted filesystem execution.
- [ ] Add prompt-injection tests using malicious statement narration.

### M5.3 — Contextual Copilot

- [ ] Add persistent collapsible side panel.
- [ ] Pass structured current-view context.
- [ ] Make current view the primary focus, not a hard data boundary.
- [ ] Allow historical lookups when relevant.
- [ ] Show active context and periods compared.
- [ ] Persist contextual threads and their references.
- [ ] Add source-linked answers.

### M5.4 — Global Finance AI and handoff

- [ ] Add separate global conversation area.
- [ ] Allow global threads to query full account history.
- [ ] Persist global threads separately.
- [ ] Add explicit contextual-to-global continuation.
- [ ] Carry summary, relevant references, and context into the global thread.
- [ ] Preserve the original contextual thread unchanged.

### M5.5 — Memory and evaluation

- [ ] Retrieve relevant workspace memory.
- [ ] Keep chat history separate from durable memory.
- [ ] Add controlled, reviewable memory updates.
- [ ] Let the user inspect and edit memory.
- [ ] Evaluate factual accuracy, source grounding, tool choice, scope adherence, and uncertainty.
- [ ] Verify the app remains useful without Ollama.

### Acceptance criteria

- [ ] Model runs locally on the target machine with acceptable stability and resource use.
- [ ] No financial data is sent to a cloud AI provider.
- [ ] Numeric answers are grounded in deterministic tool outputs.
- [ ] Responses reference supporting transactions/imports.
- [ ] Contextual AI focuses on the current view but can use historical evidence.
- [ ] Global AI can query account-wide history.
- [ ] Handoff preserves both conversation histories.
- [ ] Product remains useful when Ollama is unavailable.

**Exit deliverable:** Local AI copilot with benchmarked model, allowlisted tools, separate conversation modes, and grounded responses.

---

## M6 — Hardening, privacy verification & release

**Status: NOT STARTED**

**Goal:** Make AIBS safe and understandable to install, use, update, back up, and remove.

### Work items

- [ ] Finalize Windows installer.
- [ ] Test clean install, upgrade, uninstall, and reinstall.
- [ ] Verify vault data is not deleted during ordinary app uninstall.
- [ ] Add Ollama detection and setup guidance.
- [ ] Add model setup guidance without bundling model weights.
- [ ] Test startup failures and sidecar crashes.
- [ ] Test interrupted imports and recovery.
- [ ] Test backup/restore and vault relocation.
- [ ] Review local API binding, authentication, and permissions.
- [ ] Audit dependencies and bundled components.
- [ ] Audit logs, temp files, crash reports, and diagnostics for sensitive data.
- [ ] Test network traffic during importing, analysis, and chat.
- [ ] Verify offline operation after required dependencies are installed.
- [ ] Run performance tests with realistic statement volumes.
- [ ] Write user guide and troubleshooting documentation.
- [ ] Prepare release checklist and versioning.

### Acceptance criteria

- [ ] A non-developer can install and launch AIBS on Windows.
- [ ] Core functionality works offline after installation and required local dependencies are present.
- [ ] No unexpected financial-data transmission occurs.
- [ ] Backup and restore are verified.
- [ ] App uninstall does not silently remove the user's vault.
- [ ] AI failure does not break non-AI workflows.

**Exit deliverable:** Tested Windows release candidate.

---

## Cross-milestone engineering standards

- [ ] Type-check frontend and backend contracts.
- [ ] Add tests with every financial or persistence feature.
- [ ] Use synthetic financial data in automated tests.
- [ ] Keep secrets and real account identifiers out of source control.
- [ ] Do not log complete statement contents by default.
- [ ] Keep raw source evidence immutable.
- [ ] Make import and migration operations recoverable.
- [ ] Document important architecture decisions.
- [ ] Keep AI optional until the deterministic product is dependable.
- [ ] Avoid adding features outside the agreed MVP without an explicit scope decision.

## Decision log

| Topic | Current decision | Status |
|---|---|---|
| Project name | AIBS | DECIDED |
| Initial account scope | One account, multiple imports | DECIDED |
| Frontend | Next.js + TypeScript | PROPOSED |
| UI | MUI | PROPOSED |
| Backend | Python + FastAPI | PROPOSED |
| Local AI runtime | Ollama | SELECTED |
| AI model | Choose by benchmark on HP Victus | DEFERRED |
| Source of truth | Local filesystem vault | DIRECTION SELECTED |
| Persistent database | None initially; evaluate transient DuckDB | OPEN |
| Desktop shell | Tauri candidate | VALIDATE IN M0 |
| Python packaging | PyInstaller candidate | VALIDATE IN M0 |
| First platform | Windows | DECIDED |
| Cloud AI | Not allowed by default | DECIDED |
| Financial calculations | Deterministic backend | DECIDED |

## Change log

| Date | Update |
|---|---|
| 2026-11-29 | Initial AIBS project plan and milestone structure created. |

## Working agreement

When resuming after a break:

1. Read this file and `docs/architecture.md`.
2. Check the current milestone and completed checkboxes.
3. Review the latest code and tests before assuming a task is complete.
4. Pick one small, verifiable next task.
5. Update this file with decisions, progress, blockers, and test results.
