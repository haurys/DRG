# Gear — frozen Race Card redesign

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

> **Working candidate:** this list shows the card text used by `simulation/config-working-candidate.json` (`simulation/variants/race_cards-conditions-proposed.json`). The printed-baseline data in `data/race_cards.json` and its mirror `data/Race-Cards.md` are unchanged.

20 physical cards. A non-Condition card uses printed Effort and pays its Movement Energy cost **or** resolves its Effect without printed Effort or Movement Energy cost.

Two normal Gear slots allow at most **one equipped footwear card**. Road Trainers (two copies), Cushion Trainers, Trail Shoes, Tempo Trainers, and Carbon Racers count as footwear; Running Socks do not. The `is_footwear` flag in card data is the equipment restriction. Broad Gear `category` labels are descriptive only and impose no apparel, accessory, technology, or support limits. Equipping a new hand card spends the one Treat/Prepare opportunity **and one of two Race-card plays**; a compatible new Condition attachment has the same cost. A legal relocation of already-equipped Gear uses Treat/Prepare but no new card play.

| ID | Title | Effort / Severity | Movement Energy cost | Effect |
|---|---|---:|---:|---|
| GE-001 | Road Trainers | 7 | ⚡⚡ (2) | Asphalt: +⚡ |
| GE-002 | Road Trainers | 7 | ⚡⚡ (2) | Asphalt: +⚡ |
| GE-003 | Running Socks | 4 | ⚡ (1) | Slotted: Prevent Blister; Blister: -2 |
| GE-004 | Cushion Trainers | 6 | ⚡ (1) | ▶: +⚡; Prevent Dead Legs |
| GE-005 | Trail Shoes | 7 | ⚡⚡ (2) | Trail: +⚡⚡; Prevent Twisted Ankle |
| GE-006 | All-Weather Cap | 5 | ⚡ (1) | No -⚡ Heat/Rain; Prevent Heat Exhaustion |
| GE-007 | Tempo Trainers | 7 | ⚡⚡ (2) | ▶/▶▶: +⚡ (5 Rounds) |
| GE-008 | Tech Shirt | 4 | ⚡ (1) | No -⚡ Cold/Heat; Prevent Cold Chills |
| GE-009 | Split Shorts | 5 | ⚡ (1) | ▶: +⚡ |
| GE-010 | Glare Shades | 4 | ⚡ (1) | No -⚡ Sun; Prevent Gashed Knee |
| GE-011 | Carbon Racers | 8 | ⚡⚡ (2) | ▶▶/▶▶▶: +⚡⚡ (3 Rounds) |
| GE-012 | Hydration Belt | 6 | ⚡ (1) | +⚡ at Water; Prevent Dehydrated |
| GE-013 | Weather Shell | 6 | ⚡ (1) | No -⚡ Cold/Rain/Wind; Slotted: Prevent Cold Chills; Cold Chills: -2 |
| GE-014 | Anti-Chafe | 5 | ⚡ (1) | Slotted: Prevent Hot Spot; Hot Spot: -2 |
| GE-015 | Singlet | 5 | ⚡ (1) | No -⚡ Heat; Prevent Heat Exhaustion |
| GE-016 | Pace Watch | 8 | ⚡⚡ (2) | +⚡ (2 Rounds) |
| GE-017 | Elastic Wrap | 5 | ⚡ (1) | Twisted Ankle or Gashed Knee: -2 |
| GE-018 | Pace Band | 6 | ⚡ (1) | Gut Check: +2 |
| GE-019 | Compression Sleeves | 5 | ⚡ (1) | Slotted: Prevent Cramp/Tight Calf; Tight Calf: -2 |
| GE-020 | Support Insoles | 6 | ⚡ (1) | Concrete: +⚡; Slotted: Prevent Sore Feet; Sore Feet: -2 |

**Condition prevention and treatment (working candidate):** "Prevent X" works while the Gear is in one of the two normal Gear slots; drawing X then discards it and the runner draws a replacement. "X: -2" is an attachment: the Gear is committed to that active Condition, lowers its Severity by 2 and makes it treated, so it no longer costs the −1 movement for an untreated Condition. Running Socks, Anti-Chafe, Support Insoles, Weather Shell and Compression Sleeves can do either job, one at a time. Elastic Wrap (formerly Recovery Sleeves) attaches to one Twisted Ankle or Gashed Knee. See [Conditions](DRG-Conditions.md).

Hydration Belt gains 1 Energy at an applicable Water opportunity, at most once per opportunity. Temporary Gear counts its installation turn as the first runner-round. Energy gains trigger once per runner-turn where stated; Pace Watch grants +1 on each of its two active runner-rounds. Weather protection caps at the actual matching Energy loss and never creates Energy.
