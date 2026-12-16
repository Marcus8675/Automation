from dataclasses import dataclass
from pathlib import Path
from enum import Enum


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
    classifications: dict[str, ClassificationMetadata]

class EntityClassification(str, Enum):
    NPC = "NPC"
    LOCATION = "Location"
    ORGANIZATION = "Organization"
    DEITY = "Deity"
    ITEM = "Item"
    EVIDENCE_ARTIFACT = "EvidenceArtifact"
    SUB_LOCATION = "SubLocation"
    TITLE = "Title"
    CONCEPT = "Concept"
    UNKNOWN = "Unknown"    

@dataclass
class ClassificationMetadata:

    classification: EntityClassification
    confidence: float
    source: str
    evidence_sources: list[str]
    review_required: bool = False
    suggested_classification: str = ""
    review_reason: str = ""