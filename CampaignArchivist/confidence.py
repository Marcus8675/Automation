from CampaignArchivist.registries import (
    registry_manager,
)


def get_minimum_create_confidence():

    policy = (
        registry_manager.get_registry(
            "confidence_policy"
        ) or {}
    )

    return policy.get(
        "minimum_create_confidence",
        0.60
    )