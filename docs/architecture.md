# Campaign Knowledge System Architecture

## Purpose

The Campaign Knowledge System transforms D&D session transcripts into structured campaign knowledge suitable for long-term maintenance inside an Obsidian vault.

Design goals:

- Markdown-first architecture
- Human review before automation
- Traceable AI decisions
- Local-first operation
- Incremental automation
- Auditability

The system is intentionally split into stages so that each component has a single responsibility.

---

# System Overview

```text
Whisper Transcript
        ↓
TranscriptSummarizer
        ↓
Analysis.md
        ↓
CampaignArchivist
        ↓
ReviewReport.md

        +
        ↓

Proposal Files

        +
        ↓

Draft Notes
```

---

# Source of Truth

The Obsidian vault is authoritative.

Authoritative content:

```text
NPC Notes
Location Notes
Organization Notes
Deity Notes
Item Notes
Timeline Notes
```

Generated artifacts:

```text
Analysis Files
Review Reports
Proposal Files
Campaign Bible
World Guides
Session Summaries
```

Generated artifacts may be regenerated.

Vault notes are persistent.

---

# Hardware Environment

Host Machine

```text
CPU
Intel i9-13900K

RAM
32 GB

GPU
RTX 4090 (24 GB VRAM)
```

AI Runtime

```text
LM Studio
```

Current model

```text
qwen/qwen3-30b-a3b
```

API

```text
http://127.0.0.1:1234/v1
```

No cloud services required.

---

# Vault Structure

```text
DnD Vault/
│
├── Derby from the North/
│
│   ├── Inbox/
│   ├── Analysis/
│   ├── Sessions/
│   ├── NPCs/
│   ├── Locations/
│   ├── Organizations/
│   ├── Deities/
│   ├── Items/
│   ├── Lore/
│   ├── Timeline/
│   └── Reports/
│
├── Templates/
│
└── Automation/
    ├── review/
    ├── drafts/
    ├── logs/
    ├── proposals/
    └── backups/
```

---

# TranscriptSummarizer

Current Stable Release

```text
v0.2.4
```

Purpose

```text
Transcript
    ↓
Structured Campaign Analysis
```

Input

```text
Whisper Transcript
```

Output

```text
YYYY-MM-DD Analysis.md
```

---

## TranscriptSummarizer Pipeline

### Stage 1

Chunk Extraction

Extract:

- NPCs
- Locations
- Organizations
- Deities
- Items
- Events
- Facts

No evaluation.

No canonical decisions.

---

### Stage 2

Intermediate Merge

Merge chunk-level extraction.

Deduplicate.

Preserve facts.

Do not classify.

---

### Stage 3

Final Consolidation

Produces:

```markdown
# Session Summary

# Campaign Events

# Campaign Entity Facts

# Canonical Entities

# Possible Entities Requiring Review
```

Canonical Entities drive downstream automation.

---

# CampaignArchivist

Current Stable Release

```text
v0.3.6
```

Purpose

```text
Analysis.md
    ↓
Vault Decisions
```

Input

```text
Analysis.md
```

Output

```text
ReviewReport.md

resolver_decisions.json

*_Proposal.md

Draft Notes
```

---*
# Analysis Extraction

Class

```*ython
AnalysisExtractor
```

Produ*es:

```python
UpdatePlan
```

Res*onsibilities:

- Parse Canonical E*tities
- Parse Review Entities
- P*rse Entity Facts
- Parse Campaign *vents

---

# UpdatePlan

Current *tructure

```python
UpdatePlan

up*ate_notes

create_notes

timeline_*pdates

entity_facts

canonical_en*ities

review_entities
```

---

#*Entity Resolution

Class

```pytho*
EntityResolver
```

Valid outcome*

```text
UPDATE
CREATE
REVIEW
REL*TIONSHIP
```

---

## UPDATE

Exac* note exists in vault.

Examples:
*```text
Susan
Winter Palace
```

-*-

## CREATE

New candidate note.
*Examples:

```text
Arcane Brotherh*od
Strong Box
```

---

## REVIEW
*Likely duplicate or uncertain enti*y.

Examples:

```text
Arul*→ auril
```

---

## RELATIONSHIP
*Entity appears subordinate to anot*er entity.

Examples:

```text
Hou*e Valor representatives
        ↓
*ouse Valor
```

---

# AI Resolver*
Class

```python
AIEntityResolver*```

Purpose

Resolve ambiguous en*ities after deterministic matching*fails.

Expected output

```json
{*  "action": "CREATE|REVIEW|RELATIO*SHIP",
  "target": "...",
  "confi*ence": "...",
  "reason": "..."
}
*``

Rule

Only deterministic logic*may create:

```text
UPDATE
```

A* never directly generates UPDATE.
*---

# Review Report

Generated fi*e

```text
ReviewReport.md
```

Cu*rent sections

```markdown
Existin* Notes To Update

New Notes Sugges*ed

Entities Requiring Review

Rel*tionship Candidates

AI Resolver A*dit Log

Proposal Summary

Update *roposals

Timeline Entries
```

Pu*pose

Human review package.

---

* Resolver Audit Log

Generated fil*

```text
resolver_decisions.json
*``

Purpose

Record AI decisions f*r:

```text
CREATE

REVIEW

RELATI*NSHIP

UPDATE
```

Supports:

- au*iting
- regression testing
- debug*ing

---

# Proposal Generation

C*rrent Stable Release

```text
v0.3*6
```

Purpose

Generate update re*ommendations for existing notes.

*--

# Proposal Schema

Current pro*osal format

```json
{
  "confiden*e": "high|medium|low",

  "new_fac*s": [
    {
      "fact": "",
    * "evidence": ""
    }
  ],

  "dup*icate_facts": [],

  "new_links": *],

  "review_notes": []
}
```

--*

# Proposal Files

Examples

```t*xt
Susan_Proposal.md

Winter Palac*_Proposal.md
```

Purpose

Detaile* update recommendations.

---

# P*oposal Summary Metrics

Current me*rics

```text
High Confidence
Medi*m Confidence
Low Confidence

New F*cts
Duplicate Facts
```

---

# De*elopment Workflow

## Discovery Fi*st

Before any modification:

1. R*ad architecture.md
2. Trace curren* implementation
3. Build dependenc* map
4. Verify schema usage
5. Ide*tify affected functions

No editin* before discovery.

---

## Minima* Change Principle

Prefer:

```tex*
One function
One responsibility
O*e change
```

Avoid wide-scope edi*s.

---

## No Assumptions

Use ac*ual code.

Forbidden:

- hypotheti*al implementations
- pseudocode tr*ces
- invented functions

If code *s missing:

```text
NOT FOUND
```
*must be reported.

---

## Validat*on Required

After implementation:*
Verify:

- schema consistency
- c*ll-site consistency
- report gener*tion
- proposal export generation
*Provide:

- unified diff
- modifie* functions
- validation results

-*-

# Current Backlog

## CampaignA*chivist v0.3.7

Proposal Quality

* Improved proposal rendering
- Dup*icate fact visibility
- Link valid*tion
- Proposal dashboard metrics
* Report simplification

---

# Fut*re

## v0.3.8

Proposal Applicatio* Readiness

- stronger delta detec*ion
- proposal confidence enforcem*nt
- evidence quality improvements*
## v0.4.0

Approval workflow and *utomated note updates

---

# Oper*tional Rules

1. Vault notes are a*thoritative.
2. Generated artifact* are disposable.
3. Deterministic *ogic before AI.
4. Prefer REVIEW o*er incorrect automation.
5. Every *I decision must be explainable.
6.*TranscriptSummarizer and CampaignA*chivist remain separate systems.
7* CampaignArchivist never processes*raw transcripts.
8. TranscriptSumm*rizer never edits vault content.
`*