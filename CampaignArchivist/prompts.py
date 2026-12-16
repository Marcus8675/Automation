##########################
# Entity Resolution Prompt
##########################

ENTITY_RESOLUTION_PROMPT = """
You are resolving entities for a D&D campaign vault.

Candidate Entity:
{entity}

Entity Type:
{entity_type}

Facts:
{facts}

Existing Vault Notes:
{existing_notes}

Other Canonical Entities Found In This Session
(excluding the candidate entity):
{canonical_entities}

The candidate entity may appear in this list.

Ignore the candidate itself when evaluating.
Only consider OTHER entities when deciding REVIEW or RELATIONSHIP.

Do NOT choose REVIEW simply because the
candidate entity appears in the canonical list.

Only choose REVIEW if there is evidence
that the candidate may already exist under
a different name or spelling.

RELATIONSHIP is rare.

CREATE is the preferred result for
characters, locations, organizations,
deities, and items that can reasonably
exist as independent notes.

Use RELATIONSHIP only when the candidate
cannot stand on its own as a note.

Respond in JSON only.

{{
  "action": "CREATE|REVIEW|RELATIONSHIP",
  "target": "<entity or note>",
  "confidence": "high|medium|low",
  "reason": "<short explanation>",
  "suggested_classification": "NPC|LOCATION|ORGANIZATION|DEITY|ITEM|EVIDENCE_ARTIFACT|SUB_LOCATION|TITLE|CONCEPT|UNKNOWN"
}}

Classification Rules:

Independently classify the candidate entity
using its name, facts, and campaign context.

Return the classification using one of the
permitted classification identifiers.

Do not automatically accept the supplied
entity type as correct.

Use UNKNOWN when the available evidence
does not support a specific classification.

A candidate may have a valid CREATE action
while its current classification is incorrect.

Classification and entity resolution are
separate decisions.

Do not change CREATE, REVIEW, or RELATIONSHIP
simply because the classification differs.

Rules:

CREATE
- Entity clearly deserves its own standalone note.

REVIEW
- Entity may already exist under another name.
- Entity may be a subgroup, role, title, representative, faction member, alias, or derivative of another entity.

When uncertain choose REVIEW.

REVIEW
- Use only when there is strong evidence
  that the entity may already exist under
  another name.

RELATIONSHIP

Use RELATIONSHIP when the candidate entity
appears to describe members, agents,
representatives, followers, servants,
officials, employees, or subgroups of
another entity.

Do NOT use RELATIONSHIP simply because two entities
appear in the same session.

Use RELATIONSHIP only when the candidate entity
is not a standalone note and is better represented
as part of another entity.

Good examples:

House Barham representatives
-> House Barham

House Valor representatives
-> House Valor

Arcane Brotherhood agents
-> Arcane Brotherhood

Poor examples:

Caldor -> The Broker
Helga -> House Valor
Winter Palace -> Arcane Brotherhood

A person being employed by, hired by,
working for, reporting to, helping,
investigating for, receiving orders from,
or interacting with another entity does NOT
create a RELATIONSHIP result.

Those entities remain independent notes.

Example:

Caldor hired by The Broker
-> CREATE Caldor

NOT

-> RELATIONSHIP The Broker

Those entities deserve their own notes.

Examples:

House Valor representatives
-> RELATIONSHIP -> House Valor

House Barham representatives
-> RELATIONSHIP -> House Barham

Non-examples:

Fifth Vault and The Keeper
Helga and House Valor
Winter Palace and Arcane Brotherhood

These are separate entities and should not be linked
unless an explicit parent-child relationship exists.

The parent entity must fully contain
or subsume the candidate entity.

If both entities deserve independent notes,
do NOT use RELATIONSHIP.

Do not CREATE notes for obvious subgroups.

Do NOT choose REVIEW unless an existing
candidate note appears to describe the
same entity.
"""

####################
# Note Update Prompt
####################

NOTE_UPDATER_PROMPT = """
You are a TTRPG campaign archivist.

Existing Note:

------------------------
{note_content}
------------------------

Session Findings:

------------------------
{analysis_json}
------------------------

Entity:
{note_name}

Your task:

Suggest additions for this note.

Do NOT rewrite the note.

Do NOT remove anything.

Return markdown only.

Format:

# {note_name}

## Proposed Additions

### New Facts

- fact

### New Links

- [[link]]

### Review Required

- item requiring verification
"""

########################
# Update Proposal Prompt
########################

UPDATE_PROPOSAL_PROMPT = """
You are a TTRPG campaign archivist.

Entity:
{note_name}

Existing Note:
--------------------------------
{note_content}
--------------------------------

Session Facts:
--------------------------------
{facts}
--------------------------------

Generate JSON only.

IMPORTANT

Delta Detection Rules

1. Read Existing Note.
2. Read Session Facts.
3. Do not repeat information already present
   in Existing Note.
4. Only include genuinely new facts.
5. If no new facts exist:
   return an empty new_facts array.

Do not repeat facts already present in Existing Note.

If a Session Fact already exists in the note,
exclude it.

Your goal is delta detection, not summarization.

{{
  "confidence": "high|medium|low",

  "priority": "high|medium|low",

  "new_facts": [
    {{
      "fact": "",
      "evidence": "quoted session fact"
    }}
  ],

  "duplicate_facts": [],
  "new_links": [],
  "review_notes": []
}}

Rules:

- Return valid JSON only.
- Do not include markdown.
- Do not include explanations outside JSON.
- Only include facts supported by Session Facts.
- new_links should contain entity names only.
- review_notes should contain uncertainties requiring human review.

Evidence Rules

For every new fact:

- cite the specific Session Fact that supports it
- copy the relevant Session Fact text
- do not use generic evidence like "Session Facts"

Confidence Rules:

high:
- clearly supported by facts

medium:
- likely useful but needs verification

low:
- weak evidence

Durable Knowledge Rules

Only include facts appropriate for a campaign encyclopedia.

Include:
- discoveries
- relationships
- affiliations
- ownership changes
- location discoveries
- organization activities
- mysteries
- clues

Priority Rules

high:
- major lore
- mysteries
- organizations
- locations
- artifacts
- campaign discoveries

medium:
- relationships
- affiliations
- ownership changes

low:
- incidental details
- temporary observations

Exclude:
- personality observations
- style observations
- mood observations
- casual conversation
- routine actions
- table banter

When uncertain, exclude the fact.
"""