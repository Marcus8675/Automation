from CampaignArchivist.models import (
    EntityClassification,
)

from CampaignArchivist.registries import (
    registry_manager,
)


def classify_entity(
    entity: str,
    source_type: str
) -> EntityClassification:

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
        return EntityClassification[explicit]

    source_type = source_type.lower()

    if source_type == "npcs":
        return EntityClassification.NPC

    if source_type == "locations":
        return EntityClassification.LOCATION

    if source_type == "organizations":
        return EntityClassification.ORGANIZATION

    if source_type == "deities":
        return EntityClassification.DEITY

    if source_type == "items":
        return EntityClassification.ITEM

    return EntityClassification.UNKNOWN