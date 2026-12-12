from CampaignArchivist.models import (
    UpdatePlan,
)

from CampaignArchivist.utils import (
    normalize_entity_name,
)
    
from CampaignArchivist.registries import (
    registry_manager,
)

from CampaignArchivist.classification import (
    classify_entity,
)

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
        classifications = {}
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

                classifications[entity] = classify_entity(
                    entity,
                    current_entity_type
                )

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
            review_entities=review_entities,
            classifications=classifications
        )
