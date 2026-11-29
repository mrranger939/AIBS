# AIBS — Architecture

## 1. Architectural goals

AIBS is a local-first desktop application with a web-based UI, a local Python API, a filesystem-backed vault, and an optional local AI runtime.

Priorities:

- Financial correctness and reproducibility.
- Provenance from every transaction to its source.
- Local ownership of data.
- Simple recovery, backup, and migration.
- A deterministic core independent of an LLM.
- Narrow, auditable boundaries around AI tools and filesystem access.

## 2. High-level architecture

```text
┌────────────────────────────────────────────────────────┐
│                       AIBS Desktop                      │
│                                                        │
│  ┌──────────────────────┐  ┌────────────────────────┐  │
│  │ Next.js + TypeScript │  │ Contextual Copilot and │  │
│  │ MUI interface        │  │ Global Finance AI UI  │  │
│  └──────────┬───────────┘  └───────────┬────────────┘  │
│             └──────────────┬───────────┘               │
│                            │ local API                 │
│  ┌─────────────────────────▼────────────────────────┐ │
│  │                  FastAPI backend                  │ │
│  │ Workspace/API · Ingestion · Finance engine        │ │
│  │ Categorization · Analytics · Vault repository     │ │
│  │ Conversations/memory · AI orchestration/tools     │ │
│  └───────────────────┬──────────────────┬────────────┘ │
│                      │                  │              │
│  ┌───────────────────▼────────┐  ┌──────▼───────────┐  │
│  │ Local filesystem vault     │  │ Ollama runtime   │  │
│  │ originals + JSON/JSONL     │  │ local model      │  │
│  │ Markdown + manifests       │  │ optional         │  │
│  └────────────────────────────┘  └──────────────────┘  │
└────────────────────────────────────────────────────────┘
```

The frontend communicates with the backend over a loopback-only local API. The backend owns validation, domain logic, persistence, and AI tool execution. The vault is the durable source of truth. Ollama is an optional local dependency.

## 3. Technology choices and validation

| Component | Direction | Validation required |
|---|---|---|
| Frontend | Next.js + TypeScript | Desktop build/static-export constraints |
| UI | MUI | Theme, table performance, accessibility |
| Backend | FastAPI | Startup, lifecycle, local API security |
| Contracts | Pydantic + generated/shared TypeScript types | Prevent schema drift |
| Persistence | Versioned JSON/JSONL/Markdown + originals | Atomic writes, recovery, migration |
| Query layer | Python initially; evaluate transient DuckDB | Realistic data-volume benchmark |
| AI runtime | Ollama | Benchmark models on the HP Victus; no model selected yet |
| Desktop shell | Tauri candidate | Sidecar lifecycle, permissions, installer |
| Python packaging | PyInstaller candidate | Clean-machine packaging and compatibility |

Do not introduce a persistent database or service complexity before the single-user workload demonstrates a need.

## 4. Backend boundaries

Suggested Python package structure:

```text
services/api/app/
├── main.py
├── api/
│   ├── routes/
│   └── dependencies.py
├── domain/
│   ├── models/
│   ├── money.py
│   ├── transactions.py
│   └── categories.py
├── ingestion/
│   ├── pdf/
│   ├── csv/
│   ├── excel/
│   ├── normalize.py
│   └── validation.py
├── finance/
│   ├── reconciliation.py
│   ├── summaries.py
│   └── comparisons.py
├── analytics/
├── categorization/
├── vault/
│   ├── repository.py
│   ├── schemas.py
│   ├── migrations.py
│   └── atomic_write.py
├── conversations/
├── memory/
└── ai/
    ├── providers/
    ├── tools/
    ├── prompts/
    └── orchestration/
```

Keep domain calculations independent of FastAPI and the LLM. API routes validate requests and call domain services; they should not contain financial rules.

## 5. Vault and persistence

The vault is the durable source of truth. Derived indexes and caches must be rebuildable.

Proposed layout:

```text
FinanceVault/
├── vault.json
├── account/
│   ├── account.json
│   ├── categories.json
│   └── merchant-rules.json
├── imports/
│   └── <import-id>/
│       ├── manifest.json
│       ├── original/
│       ├── extracted/
│       ├── transactions.jsonl
│       ├── reconciliation.json
│       └── analysis.md
├── analysis/
│   ├── monthly/
│   ├── trends/
│   └── findings/
├── conversations/
│   ├── contextual/
│   └── global/
├── memory/
│   ├── account-context.md
│   ├── user-corrections.md
│   ├── known-merchants.md
│   └── findings.md
├── attachments/
├── indexes/                 # disposable/rebuildable
└── backups/
```

### Persistence rules

- Preserve every original imported file unchanged.
- Give each import a stable ID and versioned manifest.
- Give each transaction a stable ID.
- Store raw extracted values separately from normalized values.
- Record provenance: import ID, file, page/row, and source position where available.
- Store user corrections and categorization rules as explicit durable data.
- Use atomic writes (temporary file, flush, then replace).
- Validate schemas on read and write; version schemas and provide explicit migrations.
- Make import processing resumable and idempotent.
- Never rely on a derived cache as the only copy of important data.
- Provide backup/restore and vault relocation tests.

### Transaction provenance

A normalized transaction should retain, where available:

- Stable transaction ID and source import ID.
- Original and normalized transaction dates, plus value date.
- Original narration exactly as extracted.
- Normalized description and merchant.
- Original debit, credit, and balance strings.
- Normalized signed amount and currency.
- Reference/UTR/cheque/card reference.
- Source page or spreadsheet row.
- Extraction and classification status/confidence.
- Duplicate/overlap review status.
- User correction/audit metadata.

Do not discard original statement text when normalizing merchant names or descriptions.

### Duplicate and overlapping imports

Imports may overlap. Do not silently delete transactions because they look alike. Generate duplicate candidates using evidence such as date, amount, reference, narration, and balance. Preserve each source record. Consolidated views should apply a documented inclusion decision and let the user inspect and correct it.

## 6. Financial correctness

### Money representation

Use Python `Decimal` or integer minor units. Never use binary floating-point values for money calculations.

### Debit and credit normalization

Keep original debit and credit columns. Normalize to a consistent signed representation only after validating the statement's conventions. Store currency explicitly, even if the first release supports only INR.

### Reconciliation

```text
expected_closing_balance = opening_balance + total_credits - total_debits
difference = statement_closing_balance - expected_closing_balance
```

Validate running balances when available, accounting for statement-specific ordering and debit/credit conventions.

Reconciliation status must distinguish:

- `MATCHED`
- `MISMATCHED`
- `INCOMPLETE` — required balance or extraction data is missing
- `NEEDS_REVIEW` — values or records are ambiguous

Never force a match. Display the difference and supporting evidence.

### Deterministic analysis

The backend calculates credits, debits, opening/closing balances, monthly movement, category and merchant totals, period comparisons, counts, averages, large-transaction candidates, and recurring-transaction candidates. These calculations must be covered by tests with known expected results.

## 7. Statement ingestion pipeline

1. Register the import and preserve the original file.
2. Identify file type and statement structure.
3. Extract rows and source locations.
4. Normalize dates, amounts, debit/credit fields, and references.
5. Validate required fields and statement-level consistency.
6. Create transaction records with provenance.
7. Detect possible duplicates/overlaps against existing imports.
8. Apply deterministic categorization rules.
9. Produce reconciliation and an import summary.
10. Persist stages and expose review items.

Support digital PDFs, CSV, and XLSX first. Detect scanned/image-only PDFs and clearly report that OCR is required; add OCR after digital-PDF ingestion is reliable.

Account for common Indian statement patterns such as UPI, IMPS, NEFT, RTGS, card, ATM, fees, interest, reversals, and refunds. These are parsing/classification patterns, not assumptions: preserve raw narration and mark ambiguous cases for review.

## 8. Categorization

Use deterministic rules before model suggestions.

- User-editable categories and merchant normalization rules.
- Reusable rules from explicit user corrections.
- Preserve raw narration.
- Distinguish income, expense, transfer, refund, reversal, interest, and fee only when evidence supports it.
- Mark uncertain categories for review.
- Never silently overwrite a user-confirmed classification with an AI suggestion.

## 9. AI architecture

### Runtime and model selection

Ollama is the selected local-runtime direction. **No model has been selected.** Model selection is a separate milestone and must use benchmarks on the actual HP Victus (24 GB DDR5 RAM, RTX 4050 6 GB VRAM).

Benchmark candidate models for:

- Reliable tool calling and structured output.
- Financial reasoning grounded in tool results.
- Following context and scope instructions.
- Latency and throughput.
- Peak RAM, VRAM, and system swap use.
- Stability over longer sessions.
- Practical context-window behavior.

Do not choose by parameter count or a single demo. Keep model choice configurable.

### Allowlisted financial tools

Potential tools:

- `list_imports`
- `get_transactions`
- `search_transactions`
- `get_balance_summary`
- `reconcile_import`
- `get_category_breakdown`
- `compare_periods`
- `get_large_transactions`
- `get_recurring_candidates`
- `get_transaction_details`
- `get_workspace_findings`
- `get_workspace_memory`
- `save_workspace_note`

Validate tool arguments with schemas. Limit date ranges, result counts, and payload sizes. Return structured results with source references.

The model must not receive arbitrary SQL, shell, Python execution, unrestricted filesystem access, or payment capabilities.

### Contextual Copilot

The frontend supplies structured current-view context, for example:

```json
{
  "mode": "contextual",
  "view": "monthly-analysis",
  "period": "2026-10",
  "filters": {
    "category": null,
    "transactionType": "debit"
  },
  "selection": null
}
```

The current view is the primary focus, not a hard access boundary. The AI may query historical periods when useful and should identify the focus and comparison periods in its response. Each contextual thread retains its own history and enough context/reference information to reconstruct the discussion.

### Global Finance AI

Global threads can query the full available account history and workspace findings. They remain separate from contextual threads.

### Contextual-to-global handoff

On explicit user action:

1. Summarize the contextual thread.
2. Include relevant period, filters, selected entities, and source references.
3. Create or continue a global thread with that handoff context.
4. Preserve the original contextual thread unchanged.
5. Make the handoff visible to the user.

### Grounded responses

- Numeric claims must come from deterministic tool results.
- Cite transaction and import references in the UI.
- Distinguish facts from hypotheses and model-generated explanations.
- State when data is incomplete or a comparison is unavailable.
- Never invent missing transactions, merchants, balances, or causes.
- Ask a focused clarification when necessary.

### Workspace memory

Keep conversation history separate from durable workspace memory. Memory may contain account context, known merchant mappings, user corrections, and saved findings. The user must be able to inspect and edit it. AI-written memory should be controlled, reviewable, and traceable; do not silently promote every chat statement into durable memory.

## 10. Frontend information architecture

Suggested navigation:

- Overview
- Transactions
- Imports
- Analysis
- Reconciliation
- Saved Findings
- Global Finance AI
- Settings

The contextual copilot is a persistent collapsible side panel on relevant pages.

UX principles:

- Make the transaction explorer the central working surface.
- Keep extraction details out of the normal flow; expose them in import detail/review screens.
- Show source provenance from transaction detail.
- Distinguish statement values, normalized values, calculated values, and uncertain classifications.
- Use neutral surfaces and restrained color.
- Provide clear empty, loading, error, and partial-data states.
- Never show an import or reconciliation as successful before the backend confirms it.

## 11. Desktop packaging

Tauri is a candidate shell, not yet a confirmed decision. Validate it with a small spike before committing to the full application:

1. Build the Next.js UI in the intended desktop mode, likely static export if compatible.
2. Package a minimal FastAPI service as a sidecar executable.
3. Start and stop the sidecar with the desktop application's lifecycle.
4. Restrict the API to loopback and authenticate local requests appropriately.
5. Resolve the vault path through an explicit user-selected location.
6. Test import/export and file permissions.
7. Build an installer and test on a clean Windows machine without Node.js or Python installed.

Ollama remains a separate local runtime dependency. Do not bundle model weights into the installer. Provide a setup check and clear installation/model-download guidance.

## 12. Reliability, security, and testing

- Unit tests for parsing, normalization, money, categorization, reconciliation, and analytics.
- Golden-file tests using synthetic statements with known expected output.
- Integration tests for import lifecycle, persistence, and API contracts.
- UI tests for review flows and transaction exploration.
- AI evaluations for tool selection, groundedness, scope behavior, and handoff.
- Packaging tests on a clean Windows environment.
- Privacy tests for network traffic, local API exposure, logs, crash reports, and temporary files.
- Backup/restore, interrupted-write, corrupted-file, and vault-relocation tests.

Logs must not contain full statements, account numbers, or sensitive narration by default. Diagnostic export should be user-controlled and redacted.

## 13. Open architecture decisions

- Exact PDF/CSV/XLSX parsing libraries.
- Whether DuckDB is useful as a transient query engine.
- Final Tauri and Python-sidecar packaging strategy.
- Final Ollama model(s), selected only after benchmarking.
- OCR support and offline packaging.
- Exact vault migration and backup format.
- Whether a lightweight local search index is needed beyond filesystem/JSONL queries.

Resolve these through small spikes and measurable acceptance criteria rather than speculative complexity.
