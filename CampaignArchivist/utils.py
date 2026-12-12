import re


def extract_session_date(filename: str) -> str:

    iso_match = re.match(
        r"(\d{4})-(\d{2})-(\d{2})",
        filename
    )

    if iso_match:
        yyyy, mm, dd = iso_match.groups()
        return f"{yyyy}-{mm}-{dd}"

    transcript_match = re.match(
        r"(\d{2})(\d{2})(\d{2})_",
        filename
    )

    if transcript_match:
        yy, mm, dd = transcript_match.groups()
        return f"20{yy}-{mm}-{dd}"

    raise ValueError(
        f"Cannot parse session date: {filename}"
    )


def has_entity_facts(
    update_plan,
    entity_name
):

    facts = update_plan.entity_facts.get(
        entity_name,
        []
    )

    return len(facts) > 0


def extract_json(
    text
):

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(
            "No JSON found"
        )

    return text[
        start:end+1
    ]


def sanitize_filename(
    text
):

    return "".join(
        c
        for c in text
        if c.isalnum()
        or c in (
            "_",
            "-",
            " "
        )
    ).strip()


def clean_entity_name(name):

    name = re.sub(
        r"\s*\(.*?\)",
        "",
        name
    )

    return (
        name
        .replace("*", "")
        .strip()
    )


def normalize_entity_name(
    entity,
    alias_registry
):
    entity_lower = entity.strip().lower()

    canonical_info = alias_registry.get(
        entity_lower
    )

    if canonical_info and "canonical" in canonical_info:
        entity = canonical_info["canonical"]

    return clean_entity_name(entity)