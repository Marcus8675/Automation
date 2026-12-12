from dataclasses import dataclass
from pathlib import Path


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