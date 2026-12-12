CampaignArchivist Repository Rules

Repository structure is authoritative.

When modularized packages exist:

1. Discover package structure first.
2. Resolve file paths relative to package roots.
3. Do not assume modules exist in the project root.

Example:

CampaignArchivist/
├── models.py
├── utils.py
├── prompts.py
├── registries.py
├── lmstudio.py
├── vault.py
├── resolvers.py
├── extraction.py
├── reporting.py
└── campaign_archivist.py

References to:

resolvers.py

must be resolved as:

CampaignArchivist/resolvers.py

and not:

./resolvers.py

Discovery is incomplete until module path has been verified.

Repository Layout

- CampaignArchivist.py is the production script.

- backups/ contains historical copies.

- Ignore backups/ unless explicitly requested.

ACTIVE REPOSITORY RULE

The active repository is the source of truth.

Ignore:
- backups/
- archive/
- archived/
- old/
- deprecated/

unless explicitly requested.

Do not:
- modify
- validate
- search
- analyze

archived versions when an active version exists.

Protected Components

Do not modify:

- EntityResolver

- AIEntityResolver

- AnalysisExtractor

- Transcript parsing

- Canonical Entity extraction

unless explicitly requested.

Current Workflow

Analysis.md

    ↓

AI Resolver

UPDATE

CREATE

REVIEW

RELATIONSHIP

    ↓

Review Report

    ↓

Proposal Files

Preserve this workflow.

Proposal Files

Proposal files are authoritative proposal artifacts.

ReviewReport.md should contain:

- proposal summaries

- proposal references

ReviewReport.md should not contain:

- full proposal contents

CampaignArchivist Workflow

Phase 1 — Discovery

Before implementation:

Produce:

- affected functions

- affected workflow

- affected schema fields

Phase 2 — Impact Analysis

Identify:

- functions affected

- report changes

- export changes

- potential KeyErrors

- potential AttributeErrors

- signature mismatch risks

Phase 3 — Implementation

Requirements:

- minimal changes

- preserve workflow

- avoid unnecessary refactoring

Phase 4 — Validation

Run:

python -m py_compile CampaignArchivist.py

If validation fails:

follow global validation rules.

Required Output

1. Unified diff

2. Modified functions

3. Validation results

4. Risks

CampaignArchivist-Specific Rule

For architecture changes:

produce:

- dependency trace

- call-path trace

- schema trace

before implementation.

Single-function changes do not require full tracing.

Default Behavior

If uncertain:

STOP

Report findings.

Request clarification.

Never guess.

Never invent implementation details.