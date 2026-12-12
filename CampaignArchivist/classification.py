from CampaignArchivist.models import (
    EntityClassification,
)

def classify_entity(
    entity: str,
    source_type: str
) -> EntityClassification:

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