from pathlib import Path
import requests
import json
import re

MODEL_NAME = "qwen/qwen3-30b-a3b"

LM_STUDIO_API = "http://127.0.0.1:1234/v1/chat/completions"

CAMPAIGN_ROOT = Path(
    r"C:\Users\marcm\OneDrive\Documents\DnD\DnD Vault\Derby from the North"
)

INBOX = CAMPAIGN_ROOT / "Inbox"
ANALYSIS = CAMPAIGN_ROOT / "Analysis"

ANALYSIS.mkdir(
    parents=True,
    exist_ok=True
)

def extract_session_date(filename):

    filename = Path(filename).stem

    # Existing transcript format
    transcript_match = re.match(
        r"(\d{2})(\d{2})(\d{2})_",
        filename
    )

    if transcript_match:

        yy, mm, dd = transcript_match.groups()

        return f"20{yy}-{mm}-{dd}"

    # ISO date format
    iso_match = re.match(
        r"(\d{4})-(\d{2})-(\d{2})",
        filename
    )

    if iso_match:

        yyyy, mm, dd = iso_match.groups()

        return f"{yyyy}-{mm}-{dd}"

    return "Unknown"

SUMMARY_PROMPT = """
You are a D&D campaign archivist.

You are processing ONE transcript chunk.

Your job is extraction only.

Do NOT:
- determine Canonical Entities
- determine Review Entities
- classify entity importance
- merge duplicate entities across chunks
- deduplicate spelling variants

When uncertain, include the information.

Use ONLY information explicitly stated in the transcript.

Output EXACTLY the structure below.

# Session Summary

- Bullet
- Bullet
- Bullet

Maximum 5 bullets.
Maximum 1 sentence per bullet.

# Mentioned NPCs

- Entity

# Mentioned Locations

- Entity

# Mentioned Organizations

- Entity

# Mentioned Deities

- Entity

# Mentioned Items

- Entity

# Campaign Events

- Event

# Entity Facts

### Entity Name

- Fact
- Fact
- Fact

Rules

- Maximum 3 facts per entity.
- Facts must come directly from the transcript.
- Do not invent facts.
- Do not infer motives.
- Do not infer relationships.
- Do not classify entities.
- One entity per bullet.
"""

def chunk_text(text, chunk_size=12000):
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(
            text[i:i + chunk_size]
        )

    return chunks

def call_model(prompt):

    response = requests.post(
        LM_STUDIO_API,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 4000
        },
        timeout=600
    )

    if response.status_code != 200:

        print("\nLM STUDIO ERROR")
        print(response.status_code)
        print(response.text)

        response.raise_for_status()

    data = response.json()

    return (
        data["choices"][0]
        ["message"]
        ["content"]
    )

for transcript in INBOX.glob("*.txt"):

    print(
        f"Processing: {transcript.name}"
    )

    transcript_text = transcript.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    session_date = extract_session_date(
        transcript.name
    )

    chunks = chunk_text(
        transcript_text
    )

    chunk_summaries = []

    for index, chunk in enumerate(chunks, start=1):

        print(
            f"Processing chunk "
            f"{index}/{len(chunks)}"
        )

        prompt = (
            SUMMARY_PROMPT
            + "\n\nTRANSCRIPT CHUNK:\n\n"
            + chunk
        )

        chunk_summary = call_model(
            prompt
        )

        chunk_summaries.append(
            chunk_summary
        )



    combine_prompt = f"""
    Session Date: {session_date}

    You are producing the FINAL campaign analysis.

    This is the ONLY phase that determines:

    - Canonical Entities
    - Possible Entities Requiring Review

    Definitions

    Canonical Entities:
    Entities that represent durable campaign knowledge and are likely to deserve vault notes.

    Possible Entities Requiring Review:
    Entities that are uncertain, temporary, descriptive, ambiguous, weakly supported, or may not deserve vault notes.

    Classification Rules

    Canonical Priority

    Prefer Canonical when:

    - the entity is explicitly named
    - the entity participates in events
    - the entity appears in multiple chunk summaries
    - the entity appears campaign-specific

    Prefer Review only when uncertainty exists.

    An entity may be Canonical if:

    - It appears repeatedly.
    - It participates in important campaign events.
    - It has supporting facts.
    - It represents durable campaign knowledge.
    - It is clearly a named NPC, location, organization, deity, or item.

    An entity should be moved to Review if:

    - It lacks supporting facts.
    - It appears only once.
    - It may be a generic area.
    - It may be a temporary location.
    - It may be a role rather than a named entity.
    - It may be a duplicate or alternate spelling.
    - Its classification is uncertain.

    Possible Entities Requiring Review should contain:

    - uncertain spellings
    - uncertain classifications
    - generic descriptions
    - likely aliases
    - entities that may not deserve a vault note

    Do not move entities merely because facts are sparse.
    
    Canonical Entity Validation

    Canonical Entities SHOULD have supporting facts.

    If an entity has no supporting facts BUT is:

    - clearly named
    - repeatedly mentioned
    - obviously a campaign-specific person, place, group, deity, or item

    it may remain Canonical.

    Move entities to Possible Entities Requiring Review only when uncertainty exists.

    Do not include it in Canonical Entities.

    Output EXACTLY this structure.

    # Session Summary

    Provide a consolidated summary.

    # Campaign Events

    - Event

    # Campaign Entity Facts

    ### Entity Name

    - Fact
    - Fact

    # Canonical Entities

    ## NPCs

    - Entity

    ## Locations

    - Entity

    ## Organizations

    - Entity

    ## Deities

    - Entity

    ## Items

    - Entity

    # Possible Entities Requiring Review

    ## NPCs

    - Entity

    ## Locations

    - Entity

    ## Organizations

    - Entity

    ## Deities

    - Entity

    ## Items

    - Entity

    Rules

    - Canonical Entities are authoritative.
    - Possible Entities Requiring Review are authoritative.
    - An entity may appear in only one category.
    - Merge alternate spellings when confidence is high.
    - Preserve supporting facts.
    - Do not invent entities.
    - Prefer Review over Canonical when uncertain.
    """

    MAX_SUMMARIES = 5

    summary_groups = [
        chunk_summaries[i:i+MAX_SUMMARIES]
        for i in range(
            0,
            len(chunk_summaries),
            MAX_SUMMARIES
        )
    ]

    merged_summaries = []

    for group in summary_groups:

        merge_prompt = """
        You are merging partial campaign summaries.

        Your task is consolidation only.

        Preserve:

        - Session Summary
        - Mentioned NPCs
        - Mentioned Locations
        - Mentioned Organizations
        - Mentioned Deities
        - Mentioned Items
        - Campaign Events
        - Entity Facts

        Rules

        - Remove exact duplicates.
        - Merge duplicate facts.
        - Preserve unique information.
        - Preserve all entities.
        - Do not classify entities.
        - Do not determine Canonical Entities.
        - Do not determine Review Entities.
        - Do not evaluate importance.
        - Do not discard uncertain entities.

        If the same entity appears multiple times:

        - Create only one entity section.
        - Combine all facts into that section.
        - Remove duplicate facts.

        If an entity has multiple supported facts
        and participates in major campaign events,
        prefer Canonical over Review.

        Return EXACTLY the same structure you received.
        """

        merge_prompt += "\n\n".join(group)

        merged_summaries.append(
            call_model(merge_prompt)
        )

    combine_prompt += "\n\n".join(
        merged_summaries
    )


    print(
        f"Combine Prompt Length: "
        f"{len(combine_prompt)}"
    )

    try:

        summary = call_model(
            combine_prompt
        )

    except Exception as e:

        print(
            "Combine phase failed."
        )

        print(e)

        continue

    summary = summary.replace(
        "Session Date: [Unknown]",
        f"Session Date: {session_date}"
    )

    output = (
        ANALYSIS
        / f"{session_date} Analysis.md"
    )

    output.write_text(
        summary,
        encoding="utf-8"
    )

    print(
        f"Created: {output.name}"
    )
