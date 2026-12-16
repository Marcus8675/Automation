from difflib import SequenceMatcher

from CampaignArchivist.utils import (
    normalize_entity_name,
)

from CampaignArchivist.prompts import (
    ENTITY_RESOLUTION_PROMPT,
)

from CampaignArchivist.registries import (
    registry_manager,
)

from CampaignArchivist.lmstudio import (
    LMStudioClient,
)

from CampaignArchivist.policy import (
    get_classification_policy,
)

from CampaignArchivist.confidence import (
    get_minimum_create_confidence,
)

from CampaignArchivist.matching import (
    find_similar_entities,
)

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

        # print("\nAI RESOLVER PROMPT\n")
        # print(prompt[:2000])
        # print("\nEND AI RESOLVER PROMPT\n")

        result = self.model_client.generate_json(
            prompt
        )

        valid_classifications = {
            "NPC",
            "LOCATION",
            "ORGANIZATION",
            "DEITY",
            "ITEM",
            "EVIDENCE_ARTIFACT",
            "SUB_LOCATION",
            "TITLE",
            "CONCEPT",
            "UNKNOWN",
        }

        suggested = result.get(
            "suggested_classification",
            "UNKNOWN"
        )

        if not isinstance(suggested, str):
            suggested = "UNKNOWN"

        suggested = suggested.strip().upper()

        if suggested not in valid_classifications:
            suggested = "UNKNOWN"

        result["suggested_classification"] = suggested

        print(
            "AI Classification:",
            result.get(
                "suggested_classification"
            )
        )

        return result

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
# Entity Resolver
# ================================================== 
class EntityResolver:

    def __init__(
        self,
        vault_index,
        model_name,
        api_url
    ):

        self.vault_index = vault_index

        self.name_resolver = (
            CanonicalEntityResolver(
                vault_index
            )
        )

        self.ai_resolver = (
            AIEntityResolver(
                LMStudioClient(
                    model_name,
                    api_url
                )
            )
        )

    def resolve(
        self,
        entity,
        facts=None,
        canonical_entities=None,
        classification=None
    ):
        
        # Alias registry lookup
        alias_registry = registry_manager.get_registry("alias") or {}
        
        entity = normalize_entity_name(
            entity,
            alias_registry
        )

        facts = facts or []
        canonical_entities = canonical_entities or []

        from CampaignArchivist.models import (
            EntityClassification,
        )

        policy = get_classification_policy(
            classification
        )

        minimum_confidence = (
            get_minimum_create_confidence()
        )

        if (
            classification is not None
            and classification.confidence
                < minimum_confidence
        ):

            return {
                "action": "REVIEW",
                "entity": entity,
                "target": "",
                "confidence": "high",
                "reason": (
                    f"Confidence "
                    f"{classification.confidence:.2f} "
                    f"is below minimum "
                    f"{minimum_confidence:.2f}"
                )
            }

        classification_name = "UNKNOWN"
        classification_type = "UNKNOWN"

        if classification is not None:
            classification_type = classification.classification
            classification_name = classification_type.value           

        if policy == "REVIEW":

            return {
                "action": "REVIEW",
                "entity": entity,
                "target": "",
                "confidence": "high",
                "reason": (
                    f"{classification_name} "
                    "requires review before CREATE."
                )
            }

        for key, value in self.vault_index.items():

            if key.lower() == entity.lower():

                return {
                    "action": "UPDATE",
                    "entity": entity,
                    "path": value
                }

        similar_entities = find_similar_entities(
            entity,
            self.vault_index
        )

        if similar_entities:

            best_match = similar_entities[0]

            return {
                "action": "REVIEW",
                "entity": entity,
                "target": best_match["entity"],
                "confidence": "medium",
                "reason": (
                    "Potential duplicate detected "
                    "using deterministic name similarity. "
                    f"Suggested match: "
                    f"{best_match['entity']}. "
                    f"Similarity: "
                    f"{best_match['similarity']:.2f}. "
                    "Human verification required."
                )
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