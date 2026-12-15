# Labyrinthe — New Rules

**Working draft 0.4 · December 2026**  
**UNAPPROVED — NOT CURRENT GAME RULES**

## Purpose

A separate working book for proposed rules, additions, amendments and clarifications to the existing Labyrinthe rulebooks. Entries are not effective until approved by the Labyrinthe Club and incorporated into the official rules release. The official rules remain unchanged while proposals are developed and reviewed.

## How to use this book

- Submit wording, screenshots, tables or notes; record the original source and retain it for verification.
- Put each proposal under the book it belongs to. If it affects multiple books, keep one master proposal and cross-reference its ID in the other sections.
- Preserve the proposed rules in full, including costs, levels, limits, exceptions and mechanical effects. Mark any unreadable or uncertain values for checking; never guess.
- For amendments, identify the existing rule and specify whether the text is inserted, replaced or removed. Cite the target chapter, heading and repository path once known.
- Check the proposal against existing rules, related abilities, terminology, duplicated/shared content and applicable data schemas.
- Do not treat an editorial check or a GitHub pull request as rules approval. Record named Labyrinthe Club approval, date and the exact approved revision.
- Once approved, prepare a separate integration pull request against the current official source, validate the build, and record the merged commit and release when published.

### Statuses

| Status | Meaning |
|---|---|
| Draft | Captured but not yet checked |
| Ready for review | Wording and destination checked; awaiting sign-off |
| Changes requested | Feedback received; revision needed |
| Approved | Exact revision signed off by the Labyrinthe Club |
| Integrated | Approved rule merged into official source; record commit and release separately |
| Rejected / withdrawn | Retain decision and reason; do not integrate |

**Cost notation:** An asterisk (*) after a cost means the innate may be bought more than once, subject to its stated maximum.

### Proposal entry template

Copy this under the appropriate book section for each distinct proposal.

#### NR-XXXX — [Rule name]
- **Status:** Draft
- **Revision:** 1
- **Type:** Addition / Amendment / Clarification / Removal
- **Submitted by / date:** 
- **Source or evidence:** 
- **Target chapter / heading / repository file:**
- **Cross-references / affected books:**

**Proposed rule wording**

[Insert the complete rule, using the target book's normal terminology and table structure.]

**Existing wording and integration instruction (if applicable)**

[Specify what is new, replaced or removed, and exactly where.]

**Questions / consistency checks / reviewer comments**

[Record uncertainties or rule interactions.]

**Sign-off and integration**

- Approved by / date / revision: Not approved
- GitHub issue / pull request:
- Merge commit / published release:

### Proposal index

Five draft proposals await review.

| ID | Title | Target book | Status | Revision | Approval reference | Integration reference |
|---|---|---|---|---|---|---|
| NR-0001 | Bronze Golem | Evolution (Races) | Draft | 1 | Pending | — |
| NR-0002 | Great Ogre | Evolution (Races) | Draft | 1 | Pending | — |
| NR-0003 | Fire Demon | Evolution (Races) | Draft | 1 | Pending | — |
| NR-0004 | Radiate Benefits | Evolution (Classes) — All Tables | Draft | 2 | Pending | — |
| NR-0005 | Warrior subclasses – Lucky Dip Apps 2015 | En-Garde | Draft | 1 | Pending | — |

## Contents

The following sections match all 18 book folders in the repository's current book order.

### Core

- Basic Handbook
- Evolution (Classes)
- Evolution (Races)

### Class books

- At the Sharp End
- The Druids Way
- En-Garde
- Oraculum Insight
- The Wizards Grimoire
- Words From Above

### Guilds and faiths

- Divine Guidance
- Guild Directory

### Source books

- Dominion of the Circle
- The Land of the Seven Winds
- The World of Primus: Book One — The Realm of Glass
- The World of Primus: Book Two
- The World of Primus: Book Three — The Jade Empire
- Other Realms

### Supplements

- Cities and Wilds

---

## Core

### Basic Handbook

Target: `books/basic-handbook/`

*No proposals recorded yet.*

### Evolution (Classes)

Target: `books/evolution-classes/`

#### NR-0004 — Radiate Benefits

**Draft · Revision 2 · Evolution (Classes) — Post-8th Abilities for All or Most.** Source: *Radiated Benefits.pdf*, p. 1, headed “2019 Xmas Lucky Dip”. The ability heading on the sheet is **Radiate Benefits**.

Select the specific guild to which each purchase applies. These abilities function only while the purchasing character is on dungeon. The sheet states: “It is not possible to purchase the abilities multiple times, but purchases could be for different guilds.”

##### Table 7 (651pts)

| Title | Description | Available To | Cost |
|---|---|---|---:|
| I give of myself to you | Once per day, cast a single published self-affecting spell, miracle or evocation on another member of the chosen guild at touch range. Maximum 3 purchases. | ALL | 60* |
| Beacon of the Guild | All members of the chosen guild on dungeon, including the purchaser, gain +3/1 radiate life. | ALL | 100 |
| I will not let them die | All members of the chosen guild on dungeon, including the purchaser, gain an additional 6 points of live to minus. | ALL | 125 |

##### Table 8 (1001pts)

| Title | Description | Available To | Cost |
|---|---|---|---:|
| I ward them from the Elements | The purchaser must be affected by magic. All members of the chosen guild on dungeon, including the purchaser, gain +1 MAC. | ALL affected by magic | 250 |

##### Table 9 (1501pts)

| Title | Description | Available To | Cost |
|---|---|---|---:|
| They give me strength | Gain an additional 3 points of live to minus per other member of the chosen guild on dungeon. | ALL | 100 |
| My resolve is stronger | Gain an additional level of resistance if on dungeon with another member of the chosen guild. | ALL | 100 |

**Review question:** The starred innate is repeatable, to a printed maximum of 3. Does the sheet’s guild restriction require each purchase to name a different guild, or can repeats name the same guild?

### Evolution (Races)

Target: `books/evolution-races/`

#### NR-0001 — Bronze Golem

**Draft · Revision 1 · Addition to Multi-Race Options.** Source: *7+8 Bronze Golem.pdf*, p. 1, non-standard multi-race points application. The form requires the character to be named on the sheet before use. No general publication sign-off recorded.

| Level | Abilities | Cost |
|---|---|---:|
| 7 | Must have Fortitude. Worn armour partially melds with the golem and now grants innate PAC. Innate PAC (including armour via the above) now applies against all weapon blows, including pure. | +400 |
| 8 | Cannot have any DAC. Any DAC purchased from the tables now grants innate PAC instead. Innate PAC above Max AC now grants a numerical reduction to a maximum of 6 points. | +250 |

| Availability | Ability | Effect | Cost | Table | Max purchases |
|---|---|---|---:|---:|---:|
| Post-6th Golem | Fortitude | As the Tables ability. Required for level 7. | 150 | 7 | — |
| Post-8th Bronze Golem | Golemic Protection | Grants +1 innate PAC. | 60 | 10 | 3 |
| Post-8th Bronze Golem | Golemic Armour | The damage reduction from level 8 can now be increased to 9 points. | 200 | 12 | — |
| Post-8th Bronze Golem | Sturdy Golem | Locations are now calculated at ½ of permanent TBLP. | 75 | 10 | — |
| Post-8th Bronze Golem | Bronze Armour, stage 1 | The racial ¼ off solely physical now applies to any weapon blows that the golem’s own PAC applies to. | 75 | Not required | — |
| Post-8th Bronze Golem | Bronze Armour, stage 2 | The ¼ off increases to ⅓ off. | 200 | 10 | — |

**Review notes:** Richard confirmed that the level 8 threshold reads “Max AC”. Bronze Armour stage 1 does not require a table. Stage 2 retains the printed Table 10. Dashes mark fields not stated, not unlimited purchases.

#### NR-0002 — Great Ogre

**Draft · Revision 1 · Addition to Multi-Race Options.** Source: *7+8 Great Ogre.pdf*, p. 1, non-standard multi-race points application. The form requires the character to be named on the sheet before use. No general publication sign-off recorded.

| Level | Abilities | Cost |
|---|---|---:|
| 7 | +24/8 life **in total**. Life from this race goes above life capping. | +120 |
| 8 | **Fat Belly:** The ogre’s chest becomes part of its abdomen. The body (chest and abdomen) is now one location, the abdomen. Its locational life equals abdomen life +50%. **You fed me!:** If attacked by someone who gave the ogre food that day, the ogre instantly gains an adrenal surge against that attacker. | +250 |

**Post-8th Great Ogre abilities**

| Ability | Effect | Cost | Table | Max purchases |
|---|---|---:|---:|---:|
| Massive Ogre | Racial life increases from 24/8 to 30/10, still above life capping. | 100 | 11 | — |
| Fat Ogre | Works like noble staminas for Great Ogre racial life. Each purchase increases one 6/2 increment to 8/3. These increases still go above life cap. | 30* | 11 | 5 |
| Really Fat Ogre | Works like grand noble staminas. Increases a Fat Ogre life increment from 8/3 to 10/4, still above life cap. | 40* | 12 | 5 |
| Ogres Feast | Once per day, lay out a small feast. It takes at least 5 minutes to consume and grants 24/24 flesh-and-blood healing. Up to 4 people may share it; divide the healing by the number taking part. | 40* | 10 | 3 |
| Blubbery Form | Requires ½ effect blunt. Once per day for 5 minutes, the ogre is completely immune to blunt weapons (not pure). While active, its DAC is reduced to 0. | 100* | 10 | 2 |

**Review notes:** Starred costs denote repeatable purchases, up to each listed maximum. The two level 8 abilities share the single +250 cost.

#### NR-0003 — Fire Demon

**Draft · Revision 1 · Addition to Multi-Race Options.** Source: *7+8 Fire Demon.pdf*, p. 1. Non-standard points application; the character must be noted on the sheet before use.

| Level | Abilities | Cost |
|---|---|---:|
| 7 | **Infernal Fires:** May convert racial Fire Demon innates into a pool of mantic power equal to their total mana cost. The level 4 Aura does not convert. Use this pool to cast standard red spells mantically without casting damage. **Embrace the Fire:** “¼ levels” — as the Red Power master ability Self Heal, including the need for fire. (100,1) | +500 |
| 8 | If struck by a damaging fire-based attack that would inflict at least 36 TBLP before reduction, may instantly trigger an Embrace the Fire for a 72/27 Heal (CF total heal), without any other benefit. | +150 |

**Post-8th spell purchase:** May learn to cast an advanced red spell mantically using the Fire Demon pool. Cost: 20 points plus 10 per mana point of the spell. The sheet specifies “To a maximum of current tables +50% (Round down).”

| Post-8th ability | Effect | Cost | Table | Max |
|---|---|---:|---:|---:|
| Greater Immolation | Once per day, enhance an immolation innate so it heals 60 points of damage. Counts as ½ a total heal for capping. | 50 | 9 | 3 |
| Balrogs burn bright | Increase the Total Heal cap by 1. May only have total heals from this race or abilities related to this race. | 25 | 10 | 4 |
| Infernal Fires | Once per day, enhance the level 4 Aura of defence: it now destroys supernatural weapons unless Master status. An opponent cannot strike the demon with unarmed combat unless completely immune to fire. Immunity to aura of defence still applies. | 100 | 11 | 1 |

**Review notes:** Infernal Fires is the printed name for two distinct abilities. Confirm how to express “¼ levels”, “(100,1)” and the advanced-spell table limit before publication; the source notation has been retained.

---

## Class books

### At the Sharp End

Target: `books/at-the-sharp-end/`

*No proposals recorded yet.*

### The Druids Way

Target: `books/druids-way/`

*No proposals recorded yet.*

### En-Garde

Target: `books/en-garde/`

#### NR-0005 — Warrior subclasses – Lucky Dip Apps 2015

**Draft · Revision 1 · Addition to warrior subclass post-8th abilities.**

Source: photographed Lucky Dip Apps 2015 application. An asterisk indicates a repeatable purchase.

| Table | Ability | Cost | Max. |
| --- | --- | --- | --- |
| 5 | Well Equipped – Apprentice Crafted Armour | 40 | — |
| 5 | I Killed One of These Last Week! | 40* | 2 |
| 5 | Well Prepared with Scrolls | 75 | — |
| 5 | Well Equipped – Apprentice Crafted Shield | 40 | — |
| 7 | Well Equipped – Journeyman Crafted Armour | +30 | — |
| 7 | Battle Hardened | 75 | — |
| 7 | Well Equipped – Journeyman Crafted Shield | +30 | — |
| 9 | Well Equipped – Master Crafted Armour | +30 | — |
| 9 | Well Equipped – Master Crafted Shield | +30 | — |
| 10 | Battle Fury | 100 | — |

##### Ability descriptions

**Well Equipped – Apprentice Crafted Armour:** Well equipped with a suit of Apprentice crafted armour.

**Well Equipped – Journeyman Crafted Armour:** From being well equipped with Apprentice crafted armour, is now well equipped with Journeyman status armour.

**Well Equipped – Master Crafted Armour:** From the above, is now well equipped with Master status armour.

**Battle Hardened:** The first time the character would fall unconscious due to damage, they gain 36/12 temporary life, which can bring the character around. The temporary life lasts five minutes.

**I Killed One of These Last Week!:** Acts in a similar manner to Knowledge of the Arcane, but with regards to how to kill or defeat an opponent. 1/day. May be purchased twice.

**Battle Fury:** 1/day enhances an Adrenal Surge so that it grants a 50% rage, 36/12 temporary life, +2 Strength and +2 Max Damage. Lasts five minutes.

**Well Prepared with Scrolls:** Starts the day with 10 mana or spirits of handbook adventure temporary scrolls. Chosen at the start of the day.

**Well Equipped – Apprentice Crafted Shield:** Well equipped with a single Apprentice crafted shield.

**Well Equipped – Journeyman Crafted Shield:** From being well equipped with Apprentice crafted shield, is now well equipped with Journeyman status shield.

**Well Equipped – Master Crafted Shield:** From the above, is now well equipped with Master status shield.

**Review notes:** names and wording lightly standardised; check against current published abilities before approval.

### Oraculum Insight

Target: `books/oraculum-insight/`

*No proposals recorded yet.*

### The Wizards Grimoire

Target: `books/wizards-grimoire/`

*No proposals recorded yet.*

### Words From Above

Target: `books/words-from-above/`

*No proposals recorded yet.*

---

## Guilds and faiths

### Divine Guidance

Target: `books/divine-guidance/`

*No proposals recorded yet.*

### Guild Directory

Target: `books/guild-directory/`

*No proposals recorded yet.*

---

## Source books

### Dominion of the Circle

Target: `books/dominion-of-the-circle/`

*No proposals recorded yet.*

### The Land of the Seven Winds

Target: `books/land-of-the-seven-winds/`

*No proposals recorded yet.*

### The World of Primus: Book One — The Realm of Glass

Target: `books/world-of-primus-book-one/`

*No proposals recorded yet.*

### The World of Primus: Book Two

Target: `books/world-of-primus-book-two/`

*No proposals recorded yet.*

### The World of Primus: Book Three — The Jade Empire

Target: `books/world-of-primus-book-three/`

*No proposals recorded yet.*

### Other Realms

Target: `books/other-realms/`

*No proposals recorded yet.*

---

## Supplements

### Cities and Wilds

Target: `books/cities-and-wilds/`

*No proposals recorded yet.*

---

## Integration notes

Repository: https://github.com/christiffer/labyrinthe_books

The official source uses Typst and Markdown for prose and schema-validated YAML for structured rule entries. Proposed rules should remain outside the automatic publishing folders while awaiting approval. Recommended eventual repository location for the working register: `docs/proposed-rules/` (subject to maintainer agreement). Approved changes go into the appropriate existing book files through separate pull requests. Run the repository's generation, validation and build checks as applicable; inspect changed pages, and preserve an audit trail to the approval.
