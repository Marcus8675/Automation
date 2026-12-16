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

from CampaignArchivist.models import (
    SessionContext,
    UpdatePlan
)

from CampaignArchivist.utils import (
    extract_session_date,
    has_entity_facts,
    extract_json,
    sanitize_filename,
    clean_entity_name,
    normalize_entity_name,
)

from CampaignArchivist.prompts import (
    ENTITY_RESOLUTION_PROMPT,
    NOTE_UPDATER_PROMPT,
    UPDATE_PROPOSAL_PROMPT,
)

from CampaignArchivist.registries import (
    registry_manager,
)

from CampaignArchivist.lmstudio import (
    LMStudioClient,
)

from CampaignArchivist.vault import (
    VaultIndexer,
    ContextLoader
)

from CampaignArchivist.resolvers import (
    EntityResolver,
)

from CampaignArchivist.extraction import (
    AnalysisExtractor,
)

from CampaignArchivist.reporting import (
    ReviewWriter,
    ReviewReportWriter,
    DraftWriter,
)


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



# ==================================================
# Transcript Discovery
# ==================================================

def find_transcripts(inbox_folder: Path):
    return list(inbox_folder.glob("*.txt"))


# ==================================================
# Note Updater
# ==================================================

class NoteUpdater:

    def __init__(self):

        self.client = LMStudioClient(
            MODEL_NAME,
            LM_STUDIO_API
        )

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
            note_index,
            MODEL_NAME,
            LM_STUDIO_API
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

            # print("\nFIRST 1000 CHARACTERS:")
            # print(analysis_text[:1000])

            try:
                update_plan = extractor.extract(
                    analysis_text
                )

                review_registry = (
                    registry_manager.get_registry(
                        "classification_review_registry"
                    ) or {}
                )

                campaign_reviews = review_registry.get(
                    campaign_root.name,
                    {}
                )

                for entity_name, metadata in (
                    update_plan.classifications.items()
                ):
                    review_entry = campaign_reviews.get(
                        entity_name.strip().casefold()
                    )

                    if review_entry:
                        metadata.review_required = True

                        metadata.suggested_classification = (
                            review_entry.get("suggested", "")
                        )

                        metadata.review_reason = (
                            review_entry.get(
                                "reason",
                                "Manual classification review requested."
                            )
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
                    canonical_entities,
                    update_plan.classifications.get(
                       note_name
                    )
                )

                metadata = update_plan.classifications.get(
                    note_name
                )

                suggested = resolution.get(
                    "suggested_classification",
                    "UNKNOWN"
                )

                if (
                    metadata is not None
                    and isinstance(suggested, str)
                    and suggested != "UNKNOWN"
                    and suggested != metadata.classification.name
                ):

                    if not metadata.review_required:

                        metadata.review_required = True

                        metadata.suggested_classification = (
                            suggested
                        )

                        metadata.review_reason = (
                            "AI classification differs from "
                            "the extracted classification."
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
                        "target": (
                            note_name
                            if resolution.get("action") == "UPDATE"
                            else resolution.get("target", "")
                        ),
                        "confidence": (
                            "exact_match"
                            if resolution.get("action") == "UPDATE"
                            else resolution.get("confidence", "unknown")
                        ),
                        "reason": (
                            "Existing vault note matched."
                            if resolution.get("action") == "UPDATE"
                            else resolution.get("reason", "")
                        )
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