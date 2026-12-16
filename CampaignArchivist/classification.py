from CampaignArchivist.models import (
    EntityClassification,
    ClassificationMetadata,
)

from CampaignArchivist.registries import (
    registry_manager,
)


def classify_entity(
    entity: str,
    source_type: str
) -> ClassificationMetadata:

    classification_registry = (
        registry_manager.get_registry(
            "classification"
        ) or {}
    )

    entity_lower = entity.strip().lower()

    explicit = classification_registry.get(
        entity_lower
    )

    if explicit:
        return ClassificationMetadata(
            classification=
                EntityClassification[explicit],
            confidence=0.95,
            source="classification_registry",
            evidence_sources=[
                "classification_registry",
            ],
            review_required=False
        )

    source_type = source_type.lower()

    if source_type == "npcs":
        return ClassificationMetadata(
                classification=EntityClassification.NPC,
                confidence=0.70,
                source="source_type",
                evidence_sources=[
                    "source_type"
                ],
            review_required=False
        )

    if source_type == "locations":
        return ClassificationMetadata(
                classification=EntityClassification.LOCATION,
                confidence=0.70,
                source="source_type",
                evidence_sources=[
                    "source_type"
                ],
            review_required=False
            )
        return EntityClassification.LOCATION

    if source_type == "organizations":
        return ClassificationMetadata(
                classification=EntityClassification.ORGANIZATION,
                confidence=0.70,
                source="source_type",
                evidence_sources=[
                    "source_type"
                ],
            review_required=False
        )

    if source_type == "deities":
        return ClassificationMetadata(
                classification=EntityClassification.DEITY,
                confidence=0.70,
                source="source_type",
                evidence_sources=[
                    "source_type"
                ],
            review_required=False
        )

    if source_type == "items":
        return ClassificationMetadata(
                classification=EntityClassification.ITEM,
                confidence=0.70,
                source="source_type",
                evidence_sources=[
                    "source_type"
                ],
            review_required=False
        )

    return ClassificationMetadata(
            classification=EntityClassification.UNKNOWN,
            confidence=0.30,
            source="fallback",
            evidence_sources=[
                "fallback"
            ],
            review_required=True
        )