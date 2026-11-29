# AIBS — AI Banking Intelligence System

AIBS is a local-first personal finance workspace that turns bank statements into a searchable, reconcilable, explainable financial history.

## Project goal

Build a private desktop application that imports bank statements, organizes transactions, reconciles balances, provides deterministic financial analysis, and offers a locally hosted AI assistant. Financial documents, derived data, analysis, memory, and conversations stay on the user's machine by default.

The first release targets Windows and one Indian bank account. The design should remain extensible without introducing unnecessary complexity.

## Product principles

1. **Local-first and private by default:** no cloud AI provider and no external financial-data transmission by default.
2. **Correctness before intelligence:** application code performs all financial calculations; an LLM must not invent or calculate authoritative totals.
3. **Traceability:** every normalized transaction links back to its source import and original statement location where available.
4. **Preserve evidence:** retain original files and raw extracted values; never silently discard duplicate-looking records.
5. **Useful without AI:** imports, transaction exploration, categorization, and analysis work when Ollama is unavailable.
6. **Visible uncertainty:** extraction gaps, ambiguous classifications, and reconciliation differences are explicit.
7. **Persistent workspace:** the user can close AIBS and reopen the same workspace later.

## Initial scope

- One bank-account workspace with multiple independently identifiable statement imports.
- PDF, CSV, and Excel ingestion.
- Transaction extraction, normalization, categorization, and provenance.
- Import-level and consolidated account-level transaction views.
- Opening/closing balance and running-balance reconciliation.
- Monthly, category, merchant, and period-comparison analysis.
- Searchable, filterable, sortable transaction explorer.
- Local AI through Ollama, introduced after the deterministic core is dependable.
- Filesystem-backed local vault for originals, structured data, analysis, conversations, and editable memory.
- Backup, restore, and vault portability.

## Out of scope for the first release

- Multiple bank accounts or cards.
- Bank APIs, automatic synchronization, or payment initiation.
- Cloud AI or cloud-hosted financial storage.
- Investment, tax, loan, credit-score, or net-worth management.
- Automated budgeting or financial-goal execution.
- Fraud-detection claims.
- Mobile, multi-user, or cloud-sync functionality.

## Proposed technology direction

| Area | Direction |
|---|---|
| Frontend | Next.js + TypeScript |
| UI | Material UI (MUI), minimalist and restrained |
| Backend | Python + FastAPI |
| Financial calculations | Python `Decimal` or integer minor units |
| Local AI runtime | Ollama; model selection deferred to benchmark |
| Persistence | Versioned JSON/JSONL/Markdown and original files in a local vault |
| Query acceleration | Evaluate transient DuckDB; not the source of truth |
| Desktop shell | Tauri candidate |
| Python packaging | PyInstaller candidate |
| First platform | Windows |

These are proposed choices, not all final commitments. Desktop packaging must be validated early. The AI model must be selected through benchmarking on the actual HP Victus development machine.

## Workspace model

```text
AIBS
└── Bank Account Workspace
    ├── Statement Import A
    ├── Statement Import B
    ├── Statement Import C
    ├── Consolidated Transactions
    ├── Reconciliation
    ├── Monthly & Category Analysis
    ├── Saved Findings
    ├── Contextual Copilot Conversations
    ├── Global Finance AI Conversations
    └── Workspace Memory
```

Each import remains independently identifiable. Consolidated views must handle overlapping date ranges and likely duplicate transactions without destroying source evidence.

## AI interaction model

### 1. Contextual Copilot

A persistent, collapsible side panel available across the application. It receives structured context about the current page, selected period, filters, category, transaction, or import. The current view is its primary focus, not a strict data-access boundary: it may consult historical transactions and periods when useful. The UI should show the active context and comparison periods. Contextual conversations retain their own history.

### 2. Global Finance AI

A separate account-wide chat experience with access to the full available account history and saved findings. It is independent of the currently selected page or month and has separate conversation threads.

### 3. Explicit handoff

The user can explicitly continue a contextual discussion in Global Finance AI. AIBS carries a summary and relevant references into a global thread while preserving the original contextual conversation unchanged.

Both modes share the same allowlisted financial tools and workspace memory, but have separate conversation histories.

## Privacy and security requirements

- Keep originals, transactions, analysis, memory, and conversations local by default.
- Do not add telemetry or external financial-data transmission by default.
- Do not assume local inference guarantees zero network traffic; test actual behavior.
- Never send financial data to cloud model providers.
- Restrict AI to explicitly registered financial tools and controlled note/memory operations.
- Do not expose arbitrary shell, SQL, Python, or unrestricted filesystem access to the model.
- Keep core functionality available when Ollama is missing or stopped.
- Use synthetic statements during development until storage and privacy boundaries are tested.
- Protect the local API from unintended access by other processes or devices.

## Proposed repository layout

```text
aibs/
├── README.md
├── docs/
│   ├── architecture.md
│   └── plan/
│       └── progress.md
├── apps/
│   ├── web/                 # Next.js frontend
│   └── desktop/             # Tauri shell, after feasibility spike
├── services/
│   └── api/                 # FastAPI backend
├── packages/
│   └── contracts/           # Shared API schemas/types, if useful
├── tests/
│   ├── fixtures/
│   └── integration/
└── scripts/
```

Keep frontend, backend, domain logic, and vault persistence separated. Avoid premature microservices or unnecessary infrastructure.

## First-release success criteria

A user can install AIBS on Windows, create or open a local vault, import statements, inspect and correct transactions, reconcile balances, explore account history, and reopen the workspace without losing data. Local AI can answer grounded questions using deterministic financial tools, while the core product remains useful without AI.

See [Architecture](docs/architecture.md) and [Milestones & Progress](docs/plan/progress.md).
