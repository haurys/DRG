# Fuel — frozen Race Card redesign

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

> **Working candidate:** this list shows the card text used by `simulation/config-working-candidate.json` (`simulation/variants/race_cards-conditions-proposed.json`). The printed-baseline data in `data/race_cards.json` and its mirror `data/Race-Cards.md` are unchanged.

22 physical cards. A non-Condition card uses printed Effort and pays its Movement Energy cost **or** resolves its Effect without printed Effort or Movement Energy cost.

| ID | Title | Effort / Severity | Movement Energy cost | Effect |
|---|---|---:|---:|---|
| FU-001 | Energy Gel | 3 | — | +⚡⚡ |
| FU-002 | Energy Gel | 5 | ⚡ (1) | +⚡⚡ |
| FU-003 | Energy Gel | 7 | ⚡⚡ (2) | +⚡⚡ |
| FU-004 | Energy Chews | 4 | ⚡ (1) | +⚡⚡ or Dead Legs: -2 |
| FU-005 | Energy Chews | 6 | ⚡ (1) | +⚡⚡ or Dead Legs: -2 |
| FU-006 | Banana | 3 | — | +⚡⚡ or Tight Calf: -2 |
| FU-007 | Banana | 5 | ⚡ (1) | +⚡⚡ or Tight Calf: -2 |
| FU-008 | Snack Bar | 4 | ⚡ (1) | +⚡⚡ |
| FU-009 | Snack Bar | 7 | ⚡⚡ (2) | +⚡⚡ |
| FU-010 | Water Bottle | 2 | — | +⚡⚡ or Heat Exhaustion: -2 |
| FU-011 | Water Bottle | 4 | ⚡ (1) | +⚡⚡ or Heat Exhaustion: -2 |
| FU-012 | Water Bottle | 6 | ⚡ (1) | +⚡⚡ or Heat Exhaustion: -2 |
| FU-013 | Sports Drink | 3 | — | +⚡⚡ or Remedy Side Stitch |
| FU-014 | Sports Drink | 5 | ⚡ (1) | +⚡⚡ or Remedy Side Stitch |
| FU-015 | Sports Drink | 7 | ⚡⚡ (2) | +⚡⚡ or Remedy Side Stitch |
| FU-016 | Electrolytes | 4 | ⚡ (1) | +⚡⚡ or Remedy Dehydrated |
| FU-017 | Electrolytes | 6 | ⚡ (1) | +⚡⚡ or Remedy Dehydrated |
| FU-018 | Electrolytes | 8 | ⚡⚡ (2) | +⚡⚡ or Remedy Dehydrated |
| FU-019 | Salt Tabs | 5 | ⚡ (1) | +⚡⚡ or Remedy Cramp |
| FU-020 | Salt Tabs | 7 | ⚡⚡ (2) | +⚡⚡ or Remedy Cramp |
| FU-021 | Orange Slice | 3 | — | +⚡⚡ or Remedy Nausea (usable with Nausea) |
| FU-022 | Gummy Bears | 8 | ⚡⚡ (2) | +⚡⚡ |

**Condition treatment (working candidate):** a Fuel used for its Effect gives either +⚡⚡ or its named treatment, never both. "Remedy X" removes X (Severity 0). "X: -2" lowers X's Severity by 2 and makes it treated, so it no longer costs the −1 movement for an untreated Condition. Nausea blocks Fuel Effects, except Orange Slice used to remedy Nausea. See [Conditions](DRG-Conditions.md).
