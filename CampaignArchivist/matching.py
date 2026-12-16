from difflib import SequenceMatcher

from CampaignArchivist.registries import (
    registry_manager,
)


def find_similar_entities(
    entity,
    vault_index
):

    policy = (
        registry_manager.get_registry(
            "entity_matching_policy"
        ) or {}
    )

    if not policy.get(
        "enable_similarity_review",
        True
    ):
        return []

    threshold = policy.get(
        "review_similarity_threshold",
        0.85
    )

    limit = policy.get(
        "maximum_candidates",
        5
    )

    entity_lower = entity.strip().casefold()

    matches = []

    for existing in vault_index:

        existing_lower = (
            existing.strip().casefold()
        )

        if existing_lower == entity_lower:
            continue

        score = SequenceMatcher(
            None,
            entity_lower,
            existing_lower
        ).ratio()

        if score >= threshold:

            matches.append({
                "entity": existing,
                "similarity": score
            })

    matches.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return matches[:limit]