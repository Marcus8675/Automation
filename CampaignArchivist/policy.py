from CampaignArchivist.registries import (
    registry_manager,
)


def get_classification_policy(
    classification
):

    policy_registry = (
        registry_manager.get_registry(
            "classification_policy"
        ) or {}
    )

    if classification is None:
        return "REVIEW"

    return policy_registry.get(
        classification.classification.name,
        "REVIEW"
    )