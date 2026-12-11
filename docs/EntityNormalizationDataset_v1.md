# Entity Normalization Dataset v1

## Purpose

This dataset exists to support:

1. Alias Resolution
2. Title Resolution
3. Organization Normalization
4. Artifact Normalization
5. Canonical Entity Matching

This dataset should be consulted before creating new notes.

Normalization should occur BEFORE:
- CREATE
- REVIEW
- RELATIONSHIP
- UPDATE

decisions.

---

# VERIFIED NORMALIZATIONS

## People

### Brother Veric

Canonical:
- Brother Varric

Evidence:
- Brother Veric
- Brother Verick
- Brother Varric

Classification:
HIGH CONFIDENCE

---

### Blinky

Canonical:
- Blinky Kendall

Evidence:
- Blinky
- Blinky Kendall

Classification:
MEDIUM CONFIDENCE

---

### Glow Kindle

Canonical:
- Glow Kendall

Evidence:
- Glow Kindle
- Glow Kendall

Classification:
HIGH CONFIDENCE

---

### Head Magnus

Canonical:
- Magnus Hagness

Evidence:
- Head Magnus
- Magnus Hagness

Classification:
HIGH CONFIDENCE

---

# TITLE RESOLUTION

## High Priestess

Potential Canonical:
- Ira Snowmantle

Evidence:
- High Priestess
- Ira Snowmantle

Classification:
REVIEW

---

## Priestess

Potential Canonical:
- Ira Snowmantle

Evidence:
- Priestess
- Ira Snowmantle

Classification:
REVIEW

---

## Captain

Potential Canonical:
- Captain Suljack

Evidence:
- Captain
- High Captain
- Captain Suljack

Classification:
REVIEW

---

## High Captain

Potential Canonical:
- Captain Suljack

Evidence:
- High Captain
- Captain Suljack

Classification:
REVIEW

---

## Lieutenant Commander

Potential Canonical:
- Black Wake

Evidence:
- Black Wake described as lieutenant commander

Classification:
REVIEW

---

## The Keeper

Potential Canonical:
UNKNOWN

Evidence:
- The Keeper
- Keeper of the Vault

Classification:
REVIEW

---

# ORGANIZATION NORMALIZATION

## House Barram

Canonical:
- House Barham

Evidence:
- House Barram
- House Barham

Classification:
HIGH CONFIDENCE

---

## House Soul Jack

Potential Canonical:
- House Soljak

Evidence:
- House Soul Jack
- Soljak

Classification:
REVIEW

---

## Brotherhood

Potential Canonical:
- Arcane Brotherhood

Evidence:
- Brotherhood
- Arcane Brotherhood

Classification:
REVIEW

---

## High Captains

Potential Canonical:
UNKNOWN

Evidence:
- High Captains
- Captain Suljack
- House leadership

Classification:
REVIEW

---

# DEITY NORMALIZATION

## Arul

Canonical:
- Ril

Evidence:
- Arul
- Ril

Classification:
REVIEW

---

## Aril

Canonical:
- Ril

Evidence:
- Aril
- Ril

Classification:
REVIEW

---

## Ariel

Canonical:
- Ril

Evidence:
- Ariel
- Ril

Classification:
REVIEW

---

## The Rail

Canonical:
- Ril

Evidence:
- The Rail
- Ril

Classification:
REVIEW

---

# LOCATION NORMALIZATION

## White Cell Harbor

Potential Canonical:
- Whitesales Harbor

Evidence:
- White Cell Harbor
- Whitesales Harbor

Classification:
REVIEW

---

## Luskan

Potential Canonical:
- Luskin

Evidence:
- Luskan
- Luskin

Classification:
REVIEW

---

## One-Eyed Jackson

Potential Canonical:
- One-Eyed Jack's

Evidence:
- One-Eyed Jackson
- One-Eyed Jack's

Classification:
HIGH CONFIDENCE

---

# ARTIFACT NORMALIZATION

## Amulet of the Rock

Canonical:
- Rock Amulet

Evidence:
- Rock Amulet
- Amulet of the Rock

Classification:
HIGH CONFIDENCE

---

## Strong Box

Potential Canonical:
- Strong Box with Skull and Roman Numeral V

Evidence:
- Strong Box
- Lead-lined Strong Box
- Strong Box with Skull and V

Classification:
REVIEW

---

## Coin with Skull and V Symbol

Potential Canonical:
- V-Crest Coin

Evidence:
- Coin with Skull and V Symbol
- V-Crest Coin

Classification:
REVIEW

---

# ENTITY TYPE CORRECTIONS

These are not aliases.

These are classification errors.

## The Government

Current Type:
- Organization

Recommended:
- Concept

Classification:
REVIEW

---

## Noble Houses

Current Type:
- Organization

Recommended:
- Concept / Meta-Organization

Classification:
REVIEW

---

## Sterling Bloodline

Current Type:
- Organization

Recommended:
- Lineage

Classification:
REVIEW

---

# COMBAT ROLE NORMALIZATION

Combat role entities should default to REVIEW.

Examples:

- Alchemist
- Foreman
- Shadow Mage
- Stable Hand
- Warehouse Worker
- Pirate-Hatted Individual

Rule:

Do not CREATE until:

- Named
OR
- Recurring
OR
- Story-critical

---

# NORMALIZATION PRIORITY

## Priority 1

Implement immediately:

- Brother Veric -> Brother Varric
- Brother Verick -> Brother Varric
- House Barram -> House Barham
- Glow Kindle -> Glow Kendall
- Head Magnus -> Magnus Hagness
- One-Eyed Jackson -> One-Eyed Jack's
- Amulet of the Rock -> Rock Amulet

## Priority 2

Require review:

- White Cell Harbor ↔ Whitesales Harbor
- Luskan ↔ Luskin
- Priestess ↔ Ira Snowmantle
- High Priestess ↔ Ira Snowmantle
- Captain ↔ Captain Suljack
- High Captain ↔ Captain Suljack

## Priority 3

Require additional evidence:

- Arul ↔ Ril
- Aril ↔ Ril
- Ariel ↔ Ril
- The Rail ↔ Ril
- The Keeper ↔ Keeper of the Vault

---

# Implementation Order

1. Exact alias matching
2. Title resolution
3. Organization normalization
4. Artifact normalization
5. Deity normalization
6. Significance filtering