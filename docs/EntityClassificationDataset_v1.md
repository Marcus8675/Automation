# Entity Classification Dataset v1

## Purpose

This dataset exists to support future implementation of:

1. Alias Resolution

2. Title Resolution

3. Entity Classification

4. Review Candidate Filtering

5. Entity Significance Filtering

The dataset is derived from real CampaignArchivist Analysis.md outputs and should be treated as the authoritative source for future classification decisions.

---

# CREATE

## NPCs

- Helga

- Susan

- Wanda

- Kaldor

- Caldor

- Draco

- Mara

- Tessa

- Brother Varric

- Ira Snowmantle

- Elsa

- Black Wake

- Broker

- Silver Mask

- Count Alory Valor

- Morgana

- Garrett

- Dargo

- Magnus Hagness

- Haggis

- Jordan

### Criteria

Named individuals with:

- Recurring relevance

- Narrative agency

- Story impact

- Relationships to major campaign events

---

## Locations

- Winter Palace

- Dragon Beach

- Fifth Vault

- Sterling Estate

- Kerr Island

- Whitesales Harbor

- White Cell Harbor

- Sea Caves

- Warden's Haven

- One-Eyed Jack's

- South Banks Pillar

- Sixth Pillar

- Warehouse District

- Iron Chisel

- Sea Tower

- Mirabar Shield

- Northern Wind Shipping

- Currith Tower

- Balbalamir's House of Horses

- Raven Rocks

- Seven Sails Inn

### Criteria

Named locations that:

- Persist beyond one encounter

- Have narrative importance

- Support campaign exploration or lore

---

## Organizations

- Arcane Brotherhood

- House Valor

- House Barham

- House Barram

- House Currith

- Crown Council

- Swuljack Guards

- Midsummer Sales Festival

### Criteria

Named groups with:

- Structure

- Influence

- Recurring presence

---

## Artifacts / Important Objects

- Moon Warden Medallion

- Strong Box with Skull and Roman Numeral V

- Fifth Key

- Snowflake Key

- House Valor Signet Ring

- Navigational Sea Map

- Rock Amulet

- V-Crest Coin

### Criteria

Items central to:

- Mysteries

- Quests

- Lore

- Faction activity

---

# REVIEW

## Titles

- Priestess

- High Priestess

- Lieutenant Commander

- The Keeper

- Foreman

- Stable Hand

- Warehouse Manager

- Head Magnus

- High Captain

- Captain

### Why Review?

Titles may represent:

- Existing named entities

- Multiple people

- A role rather than a person

---

## Concepts

- The Government

- Noble Houses

- Sterling Bloodline

- DR (Doctor's Return)

### Why Review?

May deserve notes but often represent ideas rather than entities.

---

## Ambiguous NPCs

- Pirate-Hatted Individual

- Shadow Mage

- The Assassin with a Silver Mask

- Messenger

- Old Man

- Hellcat

- Blinky

- Glow Kendall

- Blinky Kendall

- Alchemist

- Warehouse Worker

- Gentleman Behind the Counter

- Stout-Looking Dwarf

### Why Review?

Potentially recurring but identity is uncertain.

---

## Ambiguous Organizations

- Brotherhood

- High Captains

- Baron House

- House of the Bridges

- Arcade Brotherhood

- Baron People

- Cult Men

---

## Ambiguous Objects

- Journal

- Shipping Manifest

- Tide Watch

- Brass Tide Watch

- Wooden Duck Carving

- Damaged Mask

- Strong Box

- Silver Mask

- Ranger Goddess Statue

- Strong Box with Skull and V Symbol

- Ledger Fragment

- Crate with Skull and V Symbol

- Dargo's Ledger

- Roller Skates

---

## Ambiguous Locations

- Harbor Area

- Warehouse District

- Bunker

- Ice Garden

- Archives

- The Dock Area

---

# IGNORE

## Generic Equipment

- Backpack

- Longbow

- Warhammer

- Scimitar

- Leather Armor

- Travel Satchel

- Hand Axes

- Crossbow Bolt

- Rapier

- Maul

- Hand Axe

- Bed Roll

---

## Currency

- 100 Gold

- 500 Gold Pieces

- Silver Coins

- Platinum

- Gold

---

## Common Objects

- Coffee

- Glue

- Bacon

- Eggs

- Water

- Plates

- Fork

- Room Accommodations

- Goblet

- Bucket

- Mop

- Shoe

- Propeller

- Zucchini Muffins

- Candy

- Green Feather

- Whistle

---

## Generic Locations

- The Room

- The Roof

- The Steps

- The Town

- Building

- Balcony

- Fence

- First Floor

- Second Floor

- Docks

- Shipyards

- Bridge

- Empty Wagon

- Old Cart

---

# NORMALIZE

## Character Aliases

- Brother Veric → Brother Varric

- Brother Verick → Brother Varric

- Glow Kindle → Glow Kendall

- Blinky → Blinky Kendall

---

## Organization Aliases

- House Barram → House Barham

- Currith → House Currith (Review)

---

## Deity Aliases

- Arul → Ril

- Aril → Ril

- Ariel → Ril

- The Rail → Ril

---

## Location Aliases

- White Cell Harbor ↔ Whitesales Harbor

- Luskin ↔ Luskan

- One-Eyed Jackson ↔ One-Eyed Jack's

---

## Title Resolution

- High Priestess ↔ Ira Snowmantle

- Priestess ↔ Ira Snowmantle

- Head Magnus ↔ Magnus Hagness

---

## Object Resolution

- Amulet of the Rock ↔ Rock Amulet

- Strong Box ↔ Strong Box with Skull and Roman Numeral V

---

# Special Categories

## Combat Role Actors

Examples:

- Alchemist

- Shadow Mage

- Foreman

- Stable Hand

- Pirate-Hatted Individual

Default:

REVIEW

Promotion should require:

- Name

- Recurrence

- Narrative significance

---

## Mystery Evidence Objects

Examples:

- Journal

- Shipping Manifest

- Ledger Fragment

- V-Crest Coin

- Strong Box

- Crate with Skull and V Symbol

Default:

REVIEW

Classification:

Artifact / Evidence

---

## Location + Organization Hybrids

Examples:

- Iron Chisel

- Mirabar Shield

- Northern Wind Shipping

- Balbalamir's House of Horses

These may require:

- Primary Type

- Secondary Type

rather than a single classification.

---

# Current Development Priorities

## Priority 1

Alias Resolution

Examples:

- Brother Veric / Brother Verick

- House Barram / House Barham

- Arul / Aril / Ariel / The Rail

---

## Priority 2

Title Resolution

Examples:

- High Priestess

- Priestess

- Head Magnus

- Lieutenant Commander

---

## Priority 3

Combat Role Classification

Examples:

- Alchemist

- Shadow Mage

- Stable Hand

- Foreman

---

## Priority 4

Review Candidate Filtering

Examples:

- Backpack

- Coffee

- Glue

- Whistle

---

## Priority 5

Entity Significance Filtering

Examples:

- Journal

- Shipping Manifest

- Tide Watch

- Brass Tide Watch