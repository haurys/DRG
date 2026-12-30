# Training — frozen Race Card redesign

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

> **Working candidate:** this list shows the card text used by `simulation/config-working-candidate.json` (`simulation/variants/race_cards-conditions-proposed.json`). The printed-baseline data in `data/race_cards.json` and its mirror `data/Race-Cards.md` are unchanged.

20 physical cards. A non-Condition card uses printed Effort and pays its Movement Energy cost **or** resolves its Effect without printed Effort or Movement Energy cost.

| ID | Title | Effort / Severity | Movement Energy cost | Effect |
|---|---|---:|---:|---|
| TR-001 | Long Run | 7 | ⚡⚡ (2) | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 |
| TR-002 | Long Run | 7 | ⚡⚡ (2) | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 |
| TR-003 | Base Miles | 6 | ⚡ (1) | Steady: +⚡; Dead Legs/Tight Calf: -1 |
| TR-004 | Negative Split | 8 | ⚡⚡ (2) | ▶▶: +⚡ |
| TR-005 | Tempo Run | 6 | ⚡ (1) | ▶: +⚡ |
| TR-006 | Tempo Run | 6 | ⚡ (1) | ▶: +⚡ |
| TR-007 | Intervals | 8 | ⚡⚡ (2) | ▶▶▶: +⚡ |
| TR-008 | Intervals | 8 | ⚡⚡ (2) | ▶▶▶: +⚡ |
| TR-009 | Hill Repeats | 7 | ⚡⚡ (2) | Incline: -2; Steep Incline: -1 |
| TR-010 | Hill Repeats | 7 | ⚡⚡ (2) | Incline: -2; Steep Incline: -1 |
| TR-011 | Strength Training | 5 | ⚡ (1) | Gut Check: +1; Cramp/Tight Calf: -1 |
| TR-012 | Strength Training | 5 | ⚡ (1) | Gut Check: +1; Cramp/Tight Calf: -1 |
| TR-013 | Pace Practice | 6 | ⚡ (1) | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 |
| TR-014 | Pace Practice | 6 | ⚡ (1) | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 |
| TR-015 | Trail Runs | 5 | ⚡ (1) | Trail: +⚡ |
| TR-016 | Trail Runs | 5 | ⚡ (1) | Trail: +⚡ |
| TR-017 | Form Drills | 4 | ⚡ (1) | Flat: +⚡; Hot Spot/Sore Feet: -1 |
| TR-018 | Downhill Practice | 5 | ⚡ (1) | Descent: -2; Steep Descent: -1 |
| TR-019 | Mental Toughness | 9 | ⚡⚡ (2) | Gut Check: +3 |
| TR-020 | Mental Toughness | 9 | ⚡⚡ (2) | Gut Check: +3 |

Training Condition reductions apply to one eligible active Condition once when installed; installed copies also reduce a matching newly acquired Condition under the existing stacking rule. Energy triggers resolve at most once per runner-turn.

**Condition prevention (working candidate):** "Prevent X" works while the Training is installed; drawing X then discards it and the runner draws a replacement. A Training reduction ("X: -2" or "-1") makes that Condition treated, so it no longer costs the −1 movement for an untreated Condition. See [Conditions](DRG-Conditions.md).
