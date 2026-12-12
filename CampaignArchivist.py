"""
CampaignArchivist.py

Phase 1 Skeleton

Responsibilities:

1. Monitor Inbox folder
2. Parse transcript date
3. Identify campaign
4. Run Session Analyzer
5. Load impacted notes
6. Generate proposed updates
7. Save review files

No automatic publishing yet.
"""

from pathlib import Path
from dataclasses import dataclass
from difflib import SequenceMatcher
import json
import re
import requests
import traceback


# ==================================================
# Configuration
# ==================================================

VAULT_ROOT = Path(
    r"C:\Users\marcm\OneDrive\Documents\DnD\DnD Vault"
)
print("VAULT_ROOT:", VAULT_ROOT)
print("Exists:", VAULT_ROOT.exists())

CAMPAIGNS_DIR = VAULT_ROOT

MODEL_NAME = "qwen/qwen3-30b-a3b"

LM_STUDIO_API = "http://localhost:1234/v1/chat/completions"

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
  "reason": "<short explanation>"
}}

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

# ==================================================
# Data Models
# ==================================================

@dataclass
class SessionContext:
    campaign_name: str
    transcript_file: Path
    session_date: str


@dataclass
class UpdatePlan:
    update_notes: list[str]
    create_notes: list[str]
    timeline_updates: list[str]
    entity_facts: dict
    canonical_entities: dict
    review_entities: dict


# ==================================================
# Date Parser
# ==================================================

def extract_session_date(filename: str) -> str:

    # Already ISO format
    iso_match = re.match(
        r"(\d{4})-(\d{2})-(\d{2})",
        filename
    )

    if iso_match:

        yyyy, mm, dd = iso_match.groups()

        return f"{yyyy}-{mm}-{dd}"

    # Transcript format
    transcript_match = re.match(
        r"(\d{2})(\d{2})(\d{2})_",
        filename
    )

    if transcript_match:

        yy, mm, dd = transcript_match.groups()

        return f"20{yy}-{mm}-{dd}"

    raise ValueError(
        f"Cannot parse session date: {filename}"
    )

# ==================================================
# Entity Fact Helper
# ==================================================

def has_entity_facts(
    update_plan,
    entity_name
):

    facts = update_plan.entity_facts.get(
        entity_name,
        []
    )

    return len(facts) > 0

# ==================================================
# Extract JSON Helper
# ==================================================

def extract_json(
    text
):

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:

        raise ValueError(
            "No JSON found"
        )

    return text[
        start:end+1
    ]

# ==================================================
# Filename Sanitizer
# ==================================================

def sanitize_filename(
    text
):

    return "".join(

        c

        for c in text

        if c.isalnum()
        or c in (
            "_",
            "-",
            " "
        )

    ).strip()

# ==================================================
# Normalize Entity Name
# ==================================================

def normalize_entity_name(
    entity,
    alias_registry
):
    entity_lower = entity.strip().lower()

    canonical_info = alias_registry.get(
        entity_lower
    )

    if canonical_info and "canonical" in canonical_info:
        entity = canonical_info["canonical"]

    return clean_entity_name(entity)

# ==================================================
# Registry Manager
# ================================================== 
class RegistryManager:
    """Centralized registry management component"""
    def __init__(self):
        self._registries = {}
        self._validate_registries()

    def _validate_registries(self):
        """Validate registry files exist and contain valid JSON"""
        base_path = Path(__file__).parent
        for name, filename in [
            ("alias", "data/alias_registry.json"),
            ("title", "data/title_registry.json"),
            ("suggested", "data/suggested_aliases.json")
        ]:
            full_path = base_path / filename
            if not full_path.exists():
                print(
                    f"WARNING: Registry file not found: {filename}"
                )
                self._registries[name] = {}
                continue

            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    self._registries[name] = json.load(f)
                print(
                    f"Loaded registry: {name} "
                    f"({len(self._registries[name])} entries)"
                )

            except Exception as e:
                print(
                    f"WARNING: Failed loading {filename}: {e}"
                )
                self._registries[name] = {}

    def get_registry(self, name):
        return self._registries.get(name, {})

registry_manager = RegistryManager()

# ==================================================
# Entity Resolver
# ==================================================
class CanonicalEntityResolver:

    def __init__(self, vault_index):

        self.vault_index = vault_index

    def match(self, entity):

        entity_lower = entity.lower()

        best_match = None
        best_score = 0.0

        for existing in self.vault_index:

            score = SequenceMatcher(
                None,
                entity_lower,
                existing.lower()
            ).ratio()

            if score > best_score:

                best_score = score
                best_match = existing

        if best_score >= 0.90:

            return {
                "match": best_match,
                "score": best_score
            }

        return None

class AIEntityResolver:

    def __init__(self, model_client):

        self.model_client = model_client

    def resolve(
        self,
        entity,
        entity_type,
        facts,
        candidate_notes,
        canonical_entities
    ):

        prompt = ENTITY_RESOLUTION_PROMPT.format(
            entity=entity,
            entity_type=entity_type,
            facts="\n".join(facts),
            existing_notes="\n".join(candidate_notes),
            canonical_entities="\n".join(canonical_entities)
        )

        print("\nAI RESOLVER PROMPT\n")
        print(prompt[:2000])
        print("\nEND AI RESOLVER PROMPT\n")

        return self.model_client.generate_json(
    prompt
)

# ==================================================
# Transcript Discovery
# ==================================================

def find_transcripts(inbox_folder: Path):
    return list(inbox_folder.glob("*.txt"))

# ==================================================
# Clean Entity Name
# ==================================================

def clean_entity_name(name):

    # Remove parenthetical descriptions

    name = re.sub(
        r"\s*\(.*?\)",
        "",
        name
    )

    return (
        name
        .replace("*", "")
        .strip()
    )

def get_candidate_notes(
    entity,
    vault_index,
    limit=20
):

    matches = []

    for note in vault_index:

        score = SequenceMatcher(
            None,
            entity.lower(),
            note.lower()
        ).ratio()

        matches.append(
            (score, note)
        )

    matches.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [
        note
        for score, note
        in matches[:limit]
    ]

# ==================================================
# Analysis Extractor
# ==================================================

class AnalysisExtractor:

    def extract(self, text):

        sections = {
            "NPCs": [],
            "Locations": [],
            "Organizations": [],
            "Deities": [],
            "Items": [],
            "Events": []
        }

        entity_facts = {}
        canonical_entities = {
            "NPCs": [],
            "Locations": [],
            "Organizations": [],
            "Deities": [],
            "Items": []
        }

        review_entities = {
            "NPCs": [],
            "Locations": [],
            "Organizations": [],
            "Deities": [],
            "Items": []
        }

        current_entity = None
        current_section = None

        inside_entity_facts = False
        inside_canonical_entities_block = False
        inside_review_entities_block = False

        current_entity_type = None

        alias_registry = registry_manager.get_registry("alias") or {}

        for line in text.splitlines():

            line = line.strip()

            normalized_line = line

            if normalized_line.startswith("# "):
                normalized_line = "## " + normalized_line[2:]
                       
            if normalized_line == "## Canonical Entities":

                inside_canonical_entities_block = True
                inside_review_entities_block = False
                inside_entity_facts = False

                current_entity_type = None

                continue

            if normalized_line.endswith("NPCs"):
                current_entity_type = "NPCs"
                continue

            if normalized_line.endswith("Locations"):
                current_entity_type = "Locations"
                continue

            if normalized_line.endswith("Organizations"):
                current_entity_type = "Organizations"
                continue

            if normalized_line.endswith("Deities"):
                current_entity_type = "Deities"
                continue

            if normalized_line.endswith("Items"):
                current_entity_type = "Items"
                continue

            if (
                inside_canonical_entities_block
                and current_entity_type
                and line.startswith("- ")
            ):

                entity = normalize_entity_name(
                    line[2:].strip(),
                    alias_registry
                )

                canonical_entities[
                    current_entity_type
                ].append(entity)

                continue

            if (
                inside_review_entities_block
                and current_entity_type
                and line.startswith("- ")
            ):

                entity = normalize_entity_name(
                    line[2:].strip(),
                    alias_registry
                )

                review_entities[
                    current_entity_type
                ].append(entity)

                continue

            if normalized_line == "## Possible Entities Requiring Review":

                inside_review_entities_block = True
                inside_canonical_entities_block = False
                inside_entity_facts = False

                current_entity_type = None

                continue

            if normalized_line == "## Campaign Entity Facts":
                inside_entity_facts = True
                current_section = None
                continue

            if normalized_line == "## Campaign Events":
                current_section = "Events"
                inside_entity_facts = False
                continue

            if (
                current_section == "Events"
                and line.startswith("- ")
            ):
                sections["Events"].append(
                    line[2:].strip()
                )
                continue

            if inside_entity_facts:

                if line.startswith("### "):

                    current_entity = normalize_entity_name(
                        line[4:].strip(),
                        alias_registry
                    )

                    entity_facts[current_entity] = []

                    continue

                elif (
                    current_entity
                    and line.startswith("- ")
                ):

                    entity_facts[current_entity].append(
                        line[2:].strip()
                    )

                    continue

        for entity_type in canonical_entities:

            canonical_entities[entity_type] = list(
                dict.fromkeys(
                    canonical_entities[entity_type]
                )
            )

        update_notes = []

        for entity_type in [
            "NPCs",
            "Locations",
            "Organizations",
            "Deities",
            "Items"
        ]:

            update_notes.extend(
                canonical_entities[entity_type]
            )

        update_notes = sorted(
            dict.fromkeys(update_notes)
        )

        timeline_updates = sections["Events"]

        print(
            f"Update Candidates: {len(update_notes)}"
        )

        print(
            f"Timeline Events: {len(timeline_updates)}"
        )

        for entity_type, entity_list in canonical_entities.items():

            print(
                f"{entity_type}: {len(entity_list)}"
            )

            if entity_list:

                print(entity_list[:10])

        return UpdatePlan(
            update_notes=sorted(
                set(update_notes)
            ),
            create_notes=[],
            timeline_updates=timeline_updates,
            entity_facts=entity_facts,
            canonical_entities=canonical_entities,
            review_entities=review_entities
        )


# ==================================================
# Entity Resolver
# ================================================== 
class EntityResolver:

    def __init__(self, vault_index):

        self.vault_index = vault_index

        self.name_resolver = (
            CanonicalEntityResolver(
                vault_index
            )
        )

        self.ai_resolver = (
            AIEntityResolver(
                LMStudioClient()
            )
        )

    def resolve(
        self,
        entity,
        facts=None,
        canonical_entities=None
    ):
        
        # Alias registry lookup
        alias_registry = registry_manager.get_registry("alias") or {}
        
        entity = normalize_entity_name(
            entity,
            alias_registry
        )

        facts = facts or []
        canonical_entities = canonical_entities or []

        for key, value in self.vault_index.items():

            if key.lower() == entity.lower():

                return {
                    "action": "UPDATE",
                    "entity": entity,
                    "path": value
                }

        candidate_notes = get_candidate_notes(
            entity,
            self.vault_index
        )

        ai_result = (
            self.ai_resolver.resolve(
                entity,
                "Unknown",
                facts,
                candidate_notes,
                canonical_entities
            )
        )

        print(
            f"AI Decision: {ai_result}"
        )

        if ai_result.get("action") == "UPDATE":

            ai_result["action"] = "REVIEW"

            ai_result["reason"] = (
                "AI suggested UPDATE. "
                "Only exact vault matches may UPDATE."
            )

        return ai_result

# ==================================================
# Vault Indexer
# ==================================================

class VaultIndexer:

    def __init__(self, campaign_root: Path):
        self.campaign_root = campaign_root

    def build_index(self):

        index = {}

        for md_file in self.campaign_root.rglob("*.md"):

            index[md_file.stem.lower()] = md_file

        return index


# ==================================================
# Context Loader
# ==================================================

class ContextLoader:

    def __init__(self, note_index):
        self.note_index = note_index

    def load_note(self, note_name):

        if not isinstance(note_name, str):

            print(
                f"Invalid note: {note_name}"
            )

            return None

        path = self.note_index.get(
            note_name.lower()
        )

        if not path:

            print(
                f"Missing note: {note_name}"
            )

            return None

        return path.read_text(
            encoding="utf-8"
        )


# ==================================================
# LM Studio Client
# ==================================================

class LMStudioClient:

    def generate(self, prompt):
    
        response = requests.post(
            "http://127.0.0.1:1234/v1/chat/completions",
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 8000
            },
            timeout=300
        )

        if response.status_code != 200:
            print("\n================================")
            print("LM STUDIO ERROR")
            print("================================")
            print("Status:", response.status_code)
            print(response.text)

            raise Exception(
                f"LM Studio returned {response.status_code}"
            )

        data = response.json()

        return (
            data["choices"][0]
            ["message"]
            ["content"]
        )

    def generate_json(self, prompt):

        response = self.generate(prompt)

        try:
            json_start = response.find("{")
            json_end = response.rfind("}")

            if json_start == -1 or json_end == -1:
                raise ValueError(
                    "No JSON found in model response"
                )

            json_text = response[
                json_start:json_end + 1
            ]

            return json.loads(json_text)

        except Exception as e:

            print(
                "Failed to parse AI resolver JSON:"
            )

            print(response)

            return {
                "action": "REVIEW",
                "target": "",
                "confidence": "low",
                "reason": str(e)
            }


# ==================================================
# Review Writer
# ==================================================

class ReviewWriter:

    def __init__(self, review_folder: Path):
        self.review_folder = review_folder

        self.review_folder.mkdir(
            parents=True,
            exist_ok=True
        )

    def write_candidate(
            self,
            filename,
            content):

        output_file = (
            self.review_folder / filename
        )

        output_file.write_text(
            content,
            encoding="utf-8"
        )


# ==================================================
# Note Updater
# ==================================================

class NoteUpdater:

    def __init__(self):

        self.client = LMStudioClient()

    def generate_update(
        self,
        note_name,
        note_content,
        analysis_json
    ):

        prompt = NOTE_UPDATER_PROMPT.format(
            note_content=note_content,
            analysis_json=analysis_json,
            note_name=note_name
        )

        return self.client.generate(prompt)

    def generate_update_proposal(
        self,
        note_name,
        note_content,
        facts
    ):

        prompt = UPDATE_PROPOSAL_PROMPT.format(
            note_name=note_name,
            note_content=note_content,
            facts="\n".join(facts)
        )

        result = self.client.generate(
            prompt
        )

        try:

            return json.loads(
                extract_json(
                    result
                )
            )

        except Exception:

            return {
                "confidence": "low",
                "priority": "low",
                "new_facts": [],
                "duplicate_facts": [],
                "new_links": [],
                "review_notes": []
            }

# ==================================================
# Review Report Writer
# ==================================================

class ReviewReportWriter:

    def __init__(self, review_root: Path):
        self.review_root = review_root
        self.review_root.mkdir(
            parents=True,
            exist_ok=True
        )
        
        proposal_dir = (
            self.review_root
            / "proposals"
        )
        
        self.proposal_dir = proposal_dir

        proposal_dir.mkdir(
            exist_ok=True
        )

    def write_proposal(
        self,
        entity,
        proposal
    ):

        safe_name = sanitize_filename(
            entity
        )

        path = (
            self.proposal_dir
            / f"{safe_name}_Proposal.md"
        )

        lines = []

        lines.append(
            f"# {entity}"
        )

        lines.append("")

        lines.append(f"Confidence: {proposal.get('confidence','unknown')}")

        lines.append("")

        lines.append(f"Priority: {proposal.get('priority','medium')}")

        lines.append("")

        lines.append("## Proposed Additions")


        lines.append("")

        lines.append("### New Facts")
        lines.append(
            f"Confidence: "
            f"{proposal.get('confidence','unknown')}"
        )

        lines.append(
            f"Priority: "
            f"{proposal.get('priority','medium')}"
        )


        lines.append("")

        lines.append("")

        lines.append("")

        lines.append("## Proposal Summary")
        lines.append("")
        
        lines.append("### Facts Proposed")
        for fact in proposal.get("new_facts", []):

            lines.append(f"- {fact['fact']}")
            lines.append(f"  Evidence: {fact['evidence']}")
        lines.append("### Review Notes")

        lines.append("")
        
        lines.append("")
        lines.append("### Existing Facts")
        for fact in proposal.get("duplicate_facts", []):
            lines.append(f"- {fact}")
        
        lines.append("")
        lines.append("### Links Proposed")
        for link in proposal.get("new_links", []):
            lines.append(f"- [[{link}]]")
        lines.append("## Proposed Additions")

        lines.append("")
        
        lines.append("")
        lines.append("### Review Notes")
        for note in proposal.get("review_notes", []):
            lines.append(f"- {note}")
        lines.append(
            "Generated By:"
        )

        lines.append(
            "CampaignArchivist v0.3.7"
        )

        lines.append("")

        lines.append(
            "## Proposed Additions"
        )

        lines.append("")

        lines.append(
            "### New Facts"
        )

        for fact in proposal.get(
            "new_facts",
            []
        ):

            lines.append(
                f"- {fact['fact']}"
            )

            lines.append(
                f"  Evidence: {fact['evidence']}"
            )

        lines.append("")
        lines.append(
            "### New Links"
        )

        for link in proposal.get(
            "new_links",
            []
        ):

            lines.append(
                f"- [[{link}]]"
            )

        lines.append("")

        lines.append(
            "### Review Notes"
        )

        for note in proposal.get(
            "review_notes",
            []
        ):

            lines.append(
                f"- {note}"
            )

        path.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

    def write_report(
            self,
            session_date,
            update_plan,
            missing_notes,
            review_candidates,
            updated_notes,
            relationship_candidates,
            relationship_details,
            review_details,
            resolver_decisions,
            update_proposals,
            proposal_stats
        ):

        resolver_decisions = sorted(
            resolver_decisions,
            key=lambda d: (
                d.get("action", ""),
                d.get("entity", "")
            )
        )

        report_path = (
            self.review_root
            / f"{session_date} ReviewReport.md"
        )

        audit_dir = (
            self.review_root
            / "audit"
        )

        audit_dir.mkdir(
            exist_ok=True
        )

        (audit_dir / "resolver_decisions.json").write_text(
            json.dumps(
                resolver_decisions,
                indent=2
            ),
            encoding="utf-8"
        )

        lines = []

        lines.append("## Proposal Summary")
        lines.append("")
        lines.append("### Confidence Levels")
        lines.append(f"- High Confidence: {proposal_stats['high']}")
        lines.append(f"- Medium Confidence: {proposal_stats['medium']}")
        lines.append(f"- Low Confidence: {proposal_stats['low']}")
        lines.append("")

        lines.append("### Fact Counts")
        lines.append(f"- New Facts: {proposal_stats['new_fact_count']}")
        lines.append(f"- Duplicate Facts: {proposal_stats['duplicate_fact_count']}")
        lines.append("")

        lines.append("### Priority Breakdown")
        lines.append(f"- High Priority: {proposal_stats['high_priority']}")
        lines.append(f"- Medium Priority: {proposal_stats['medium_priority']}")
        lines.append(f"- Low Priority: {proposal_stats['low_priority']}")
        lines.append("")

        lines.append(
            "# CampaignArchivist Review Report"
        )

        lines.append("")
        lines.append(
            f"Session Date: {session_date}"
        )

        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(
            "## Proposal Summary"
        )

        lines.append("")

        lines.append(
            f"High Confidence: "
            f"{proposal_stats['high']}"
        )

        lines.append(
            f"Medium Confidence: "
            f"{proposal_stats['medium']}"
        )

        lines.append(
            f"Low Confidence: "
            f"{proposal_stats['low']}"
        )

        lines.append(
            f"New Facts: "
            f"{proposal_stats['new_fact_count']}"
        )

        lines.append(
            f"Duplicate Facts: "
            f"{proposal_stats['duplicate_fact_count']}"
        )

        total_proposals = (
            proposal_stats["high"]
            + proposal_stats["medium"]
            + proposal_stats["low"]
        )

        lines.append(
            f"Total Proposals: {total_proposals}"
        )

        lines.append(
            f"High Priority: "
            f"{proposal_stats['high_priority']}"
        )

        lines.append(
            f"Medium Priority: "
            f"{proposal_stats['medium_priority']}"
        )

        lines.append(
            f"Low Priority: "
            f"{proposal_stats['low_priority']}"
        )

        lines.append("")
        lines.append(
            "## Existing Notes To Update"
        )
        lines.append("")

        existing_updates = sorted(
            set(updated_notes)
        )

        if existing_updates:

            for note in existing_updates:

                if isinstance(note, dict):
                    lines.append(
                        f"- {note.get('entity','Unknown')}"
                    )
                else:
                    lines.append(
                        f"- {note}"
                    )

        else:

            lines.append(
                "_None Identified_"
            )

        lines.append("")
        lines.append(
            "## New Notes Suggested"
        )
        lines.append("")

        if missing_notes:

            for note in sorted(
                set(missing_notes)
            ):
                lines.append(
                    f"- {note}"
                )

            for note in update_plan.create_notes:
                if isinstance(note, dict):
                    lines.append(
                        f"- {note.get('entity','Unknown')}"
                    )
                else:
                    lines.append(
                        f"- {note}"
                    )

        lines.append("")
        lines.append(
            "## Timeline Entries"
        )
        lines.append("")

        if update_plan.timeline_updates:

            for event in update_plan.timeline_updates:

                if isinstance(event, dict):

                    name = event.get(
                        "event",
                        "Unknown Event"
                    )

                    details = event.get(
                        "details",
                        ""
                    )

                    lines.append(
                        f"### {name}"
                    )

                    lines.append(
                        details
                    )

                    lines.append("")

                else:

                    lines.append(
                        f"- {event}"
                    )

        else:

            lines.append(
                "_No Timeline Changes_"
            )
        lines.append("")
        lines.append(
            "## Entities Requiring Review"
        )
        lines.append("")

        if review_candidates:

            for item in review_details:

                lines.append(
                    f"### {item['entity']}"
                )

                lines.append(
                    f"Suggested Match: {item['target']}"
                )

                lines.append(
                    f"Confidence: {item.get('confidence', 'unknown')}"
                )

                lines.append("")
                lines.append(
                    item['reason']
                )

                lines.append("")

        else:

            lines.append(
                "_None Identified_"
            )

        lines.append("")
        lines.append("## Relationship Candidates")
        lines.append("")

        if relationship_candidates:

            for item in relationship_details:

                lines.append(
                    f"### {item['entity']}"
                )

                lines.append(
                    f"Parent: {item['target']}"
                )

                lines.append(
                    f"Confidence: {item.get('confidence', 'unknown')}"
                )

                lines.append("")
                lines.append(
                    item['reason']
                )

                lines.append("")

        else:

            lines.append("_None Identified_")

        lines.append("")
        lines.append("## AI Resolver Audit Log")
        lines.append("")
        
        if resolver_decisions:

            for item in resolver_decisions:

                lines.append(
                    f"### {item['entity']}"
                )

                lines.append(
                    f"Action: {item['action']}"
                )

                lines.append(
                    f"Target: {item['target']}"
                )

                lines.append(
                    f"Confidence: {item.get('confidence', 'unknown')}"
                )

                lines.append("")

                lines.append(
                    item['reason']
                )

                lines.append("")     

        lines.append("")
        lines.append(
            "## Update Proposals"
        )
        lines.append("")

        for proposal in update_proposals:
            proposal_text = []

            proposal_text.append(
                f"# {proposal['entity']}"
            )

            proposal_text.append("")

            proposal_text.append(
                f"Confidence: "
                f"{proposal['confidence']}"
            )

            proposal_text.append("")

            proposal_text.append(
                "Generated By:"
            )

            proposal_text.append(
                "CampaignArchivist v0.3.7"
            )

            proposal_text.append("")

            proposal_text.append(
                "## Proposed Additions"
            )

            proposal_text.append("")
            proposal_text.append(
                "## New Facts"
            )

            if proposal["duplicate_facts"]:

                lines.append("")
                lines.append(
                    "##### Existing Facts"
                )
                lines.append("")

                for fact in proposal[
                    "duplicate_facts"
                ]:

                    lines.append(
                        f"- {fact}"
                    )

            for fact in proposal["new_facts"]:

                proposal_text.append(
                    f"- {fact['fact']}"
                )

                proposal_text.append(
                    f"  Evidence: {fact['evidence']}"
                )

            proposal_text.append("")
            proposal_text.append(
                "## New Links"
            )

            for link in proposal["new_links"]:

                proposal_text.append(
                    f"- [[{link}]]"
                )

## Reviewer Notes
            proposal_text.append("")
            proposal_text.append(
                "## Review Notes"
            )

            for note in proposal["review_notes"]:

                proposal_text.append(
                    f"- {note}"
                )

            self.write_proposal(
                proposal["entity"],
                proposal
            )
            
            filename = (
                sanitize_filename(
                    proposal["entity"]
                )
                + "_Proposal.md"
            )

            lines.append(
                f"### {proposal['entity']}"
            )

            lines.append("")

            lines.append(
                f"Proposal File: {filename}"
            )

            lines.append(
                f"Confidence: "
                f"{proposal['confidence']}"
            )

            lines.append(
                f"Priority: "
                f"{proposal['priority']}"
            )

            lines.append("")   

        report_path.write_text(
                "\n".join(lines),
                encoding="utf-8"
            )    

        print(
            f"Review Report Written:"
            f" {report_path.name}"
        )

# ==================================================
# Draft Writer
# ==================================================

class DraftWriter:

    def __init__(self, draft_folder: Path):

        self.draft_folder = draft_folder

        self.draft_folder.mkdir(
            parents=True,
            exist_ok=True
        )

    def write(
        self,
        note_name,
        content
    ):

        safe_name = re.sub(
            r'[<>:"/\\\\|?*]',
            "_",
            note_name
        )

        output_file = (
            self.draft_folder
            / f"{safe_name}.md"
        )

        output_file.write_text(
            content,
            encoding="utf-8"
        )

        print(
            f"SAVED: {output_file}"
        )

    def create_draft_note(
        self,
        entity_name,
        facts=None
    ):

        facts = facts or []

        known_facts = "\n".join(
            f"- {fact}"
            for fact in facts
        )

        return (
f"""# {entity_name}

Status: Draft

Generated By:
CampaignArchivist v0.3.7

## Known Facts

{known_facts}

## Review Required

Verify classification.
Verify relationships.
Verify facts.
"""
        )

# ==================================================
# Main Orchestrator
# ==================================================

class CampaignArchivist:

    def run_campaign(self, campaign_root: Path):

        analysis_dir = campaign_root / "Analysis"

        review = (
            VAULT_ROOT
            / "Automation"
            / "review"
            / campaign_root.name
        )

        drafts = (
            VAULT_ROOT
            / "Automation"
            / "drafts"
            / campaign_root.name
        )

        draft_writer = DraftWriter(
            drafts
        )

        drafts.mkdir(
            parents=True,
            exist_ok=True
        )

        analysis_files = list(
            analysis_dir.glob("* Analysis.md")
        )

        print(
            f"Analysis Directory: {analysis_dir}"
        )

        print(
            f"Analysis Files Found: {len(analysis_files)}"
        )

        for f in analysis_files:
            print(
                f"Found Analysis: {f.name}"
            )

        if not analysis_files:
            return


        indexer = VaultIndexer(
            campaign_root
        )

        note_index = indexer.build_index()

        loader = ContextLoader(
            note_index
        )

        resolver = EntityResolver(
            note_index
        )

        review_writer = ReviewWriter(
            review
        )

        report_writer = ReviewReportWriter(
            review
        )

        note_updater = NoteUpdater()

        extractor = AnalysisExtractor()

        for analysis_file  in analysis_files:
            print("Processing:", analysis_file.name)
            date = extract_session_date(
                analysis_file.name
            )
            print(f"Session Date: {date}")

            analysis_text  = analysis_file.read_text(
                encoding="utf-8"
            )

            print("\nFIRST 1000 CHARACTERS:")
            print(analysis_text[:1000])

            try:
                update_plan = extractor.extract(
                    analysis_text
                )

            except Exception as e:

                print(
                    f"Skipping transcript due to error: {analysis_file.name}"
                )

                print(e)

                traceback.print_exc()

                continue

            analysis_json = json.dumps(
            {
                "update_notes":
                    update_plan.update_notes,
                "create_notes":
                    update_plan.create_notes,
                "timeline_updates":
                    update_plan.timeline_updates
            },
            indent=2
        )

            print(
                f"Updates Found: "
                f"{len(update_plan.update_notes)}"
            )

            print(
                f"Creates Found: "
                f"{len(update_plan.create_notes)}"
            )

            print(
                f"Timeline Events: "
                f"{len(update_plan.timeline_updates)}"
            )

            missing_notes = []
            review_candidates = []
            relationship_candidates = []
            review_details = []
            relationship_details = []
            resolver_decisions = []
            update_proposals = []

            updated_notes = []

            update_count = 0
            create_count = 0
            review_count = 0

            proposal_high = 0
            proposal_medium = 0
            proposal_low = 0

            proposal_high_priority = 0
            proposal_medium_priority = 0
            proposal_low_priority = 0

            new_fact_count = 0
            duplicate_fact_count = 0

            review_set = set()

            for entity_list in update_plan.review_entities.values():
                review_set.update(entity_list)

            print(
                f"Review Set Size: {len(review_set)}"
            )
            print(
                sorted(list(review_set))[:20]
            )

            for note_name in update_plan.update_notes:

                # Anything flagged by TranscriptSummarizer
                # as needing review never reaches
                # CREATE or UPDATE processing.

                if note_name in review_set:

                    review_count += 1
                    
                    print(
                        f"Review entity: {note_name}"
                    )

                    review_candidates.append(
                        note_name
                    )

                    review_details.append(
                        {
                            "entity": note_name,
                            "target": "",
                            "confidence": "high",
                            "reason":
                                "Flagged by TranscriptSummarizer"
                        }
                    )

                    continue

                facts = update_plan.entity_facts.get(
                    note_name,
                    []
                )

                canonical_entities = update_plan.update_notes

                resolution = resolver.resolve(
                    note_name,
                    facts,
                    canonical_entities
                )

                print(
                    f"Resolver Action: "
                    f"{resolution['action']} "
                    f"{note_name}"
                )

                if resolution["action"] == "REVIEW":

                    review_count += 1

                    review_candidates.append(
                        note_name
                    )

                    review_details.append(
                        {
                            "entity": note_name,
                            "target": resolution.get(
                                "target",
                                ""
                            ),
                            "confidence": resolution.get(
                                "confidence",
                                ""
                            ),
                            "reason": resolution.get(
                                "reason",
                                ""
                            )
                        }
                    )

                    continue

                resolver_decisions.append(
                    {
                        "entity": note_name,
                        "action": resolution.get("action"),
                        "target": resolution.get("target", ""),
                        "confidence": resolution.get("confidence", ""),
                        "reason": resolution.get("reason", "")
                    }
                )

                if resolution["action"] == "RELATIONSHIP":

                    review_count += 1

                    print(
                        f"Relationship: "
                        f"{note_name} -> "
                        f"{resolution.get('target','')}"
                    )

                    relationship_candidates.append(
                        note_name
                    )

                    relationship_details.append(
                        {
                            "entity": note_name,
                            "target": resolution.get(
                                "target",
                                ""
                            ),
                            "confidence": resolution.get(
                                "confidence",
                                ""
                            ),
                            "reason": resolution.get(
                                "reason",
                                ""
                            )
                        }
                    )

                    continue
                 
                if resolution["action"] == "CREATE":

                    missing_notes.append(
                        note_name
                    )

                    create_count += 1

                    if not facts:

                        for key in update_plan.entity_facts:

                            if key.lower() == note_name.lower():

                                facts = update_plan.entity_facts[key]

                                break

                    if not facts:

                        facts = [
                            f"Referenced during session {date}"
                        ]

                    print(
                        f"Creating draft: {note_name}"
                    )
                    
                    draft_writer.write(
                        note_name,
                        draft_writer.create_draft_note(
                            note_name,
                            facts
                        )
                    )

                    continue

                if resolution["action"] == "UPDATE":

                    note_content = loader.load_note(
                        note_name
                    )

                    if not note_content:

                        print(
                            f"ERROR: Resolver indicated UPDATE "
                            f"but note was missing: {note_name}"
                        )

                        continue

                    print(
                        f"Loaded existing note: "
                        f"{note_name}"
                    )

                    update_count += 1

                    updated_notes.append(
                        note_name
                    )

                    facts = update_plan.entity_facts.get(
                        note_name,
                        []
                    )

                    proposal = (
                        note_updater.generate_update_proposal(
                            note_name,
                            note_content,
                            facts
                        )
                    )

                    validated_links = []

                    for link in proposal.get(
                        "new_links",
                        []
                    ):

                        if link.lower() in note_index:

                            validated_links.append(
                                link
                            )

                    proposal["new_links"] = sorted(
                        set(validated_links)
                    )

                    new_fact_count += len(
                        proposal.get(
                            "new_facts",
                            []
                        )
                    )

                    duplicate_fact_count += len(
                        proposal.get(
                            "duplicate_facts",
                            []
                        )
                    )

                    confidence = proposal.get(
                        "confidence",
                        "low"
                    )

                    priority = proposal.get(
                        "priority",
                        "medium"
                    )

                    if priority == "high":

                        proposal_high_priority += 1

                    elif priority == "medium":

                        proposal_medium_priority += 1

                    else:

                        proposal_low_priority += 1

                    if confidence == "high":

                        proposal_high += 1

                    elif confidence == "medium":

                        proposal_medium += 1

                    else:

                        proposal_low += 1

                    if (
                        proposal.get(
                            "confidence",
                            "low"
                        ) == "low"
                    ):

                        continue

                    update_proposals.append(
                        {
                            "entity": note_name,

                            "confidence": proposal.get(
                                "confidence",
                                "low"
                            ),

                            "priority": proposal.get(
                                "priority",
                                "medium"
                            ),

                            "new_facts": proposal.get(
                                "new_facts",
                                []
                            ),

                            "duplicate_facts": proposal.get(
                                "duplicate_facts",
                                []
                            ),

                            "new_links": proposal.get(
                                "new_links",
                                []
                            ),

                            "review_notes": proposal.get(
                                "review_notes",
                                []
                            ),

                            "facts": facts
                        }
                    )
            
            print(
                f"Updates: {update_count}"
            )

            print(
                f"Draft Notes Created: {create_count}"
            )

            print(
                f"Reviews: {review_count}"
            )

            proposal_stats = {
                "high": proposal_high,
                "medium": proposal_medium,
                "low": proposal_low,

                "high_priority":
                    proposal_high_priority,

                "medium_priority":
                    proposal_medium_priority,

                "low_priority":
                    proposal_low_priority,

                "new_fact_count":
                    new_fact_count,

                "duplicate_fact_count":
                    duplicate_fact_count
            }

            report_writer.write_report(
                date,
                update_plan,
                missing_notes,
                review_candidates,
                updated_notes,
                relationship_candidates,
                relationship_details,
                review_details,
                resolver_decisions,
                update_proposals,
                proposal_stats
            )

            processed_dir = (
                campaign_root
                / "Analysis"
                / "Processed"
            )

            processed_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            target = (
                processed_dir
                / analysis_file.name
            )

            if target.exists():
                target.unlink()

            analysis_file.rename(target)



# ==================================================
# Entry Point
# ==================================================

# client = LMStudioClient()

# reply = client.generate(
#     "Reply ONLY with the word SUCCESS."
# )

# print("\nLM STUDIO TEST:")
# print(reply)

if __name__ == "__main__":

    archivist = CampaignArchivist()

    for campaign in CAMPAIGNS_DIR.iterdir():

        if (
            campaign.is_dir()
            and campaign.name not in [
                ".obsidian",
                "Automation",
                "Templates"
            ]
        ):
            archivist.run_campaign(campaign)