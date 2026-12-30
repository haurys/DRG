# Condition — working candidate

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

> **Working candidate:** these are the Condition cards and rules used by `simulation/config-working-candidate.json` (card file `simulation/variants/race_cards-conditions-proposed.json`, engine option `condition_rules: "proposed"`). The printed-baseline cards in `data/race_cards.json` are unchanged; the earlier printed text is listed at the end.

16 physical cards. A Condition prints **Severity**, not Effort. It enters play when drawn and cannot be played for Movement.

## How Conditions work

1. **Draw.** A drawn Condition is revealed and placed in front of the runner, then the runner draws a replacement card. If a slotted Gear card or installed Training card prevents that Condition, discard it instead and draw a replacement.
2. **Limit of 3.** A runner can have at most three active Conditions. When a fourth is drawn, compare it with the three already in play and discard the one with the **lowest Severity**. If the new Condition ties for lowest, discard the new one and keep the existing three. Gear attached to a discarded Condition is discarded with it.
3. **−1 movement for each untreated Condition.** Subtract 1 from the Movement Result for each active Condition that is **untreated**. With the limit, this is never more than −3.
4. **Treated.** A Condition is treated once a Gear card is attached to it, or once Fuel, Training or a station has lowered its Severity. It does not have to reach 0. A treated Condition no longer costs −1 movement, but its printed Effect still applies while its Severity is above 0.
5. **Removed.** A remedy (named Fuel, Water or Aid) sets Severity to 0. A Condition that does not last discards at 0; one that **lasts** stays in front of the runner for the rest of the race, at 0 if remedied.

**Symbols:** ▶ Steady, ▶▶ Race, ▶▶▶ Push, ⚡ Energy. "−⚡" means that Pace costs 1 extra Energy. "+2" on a surface or route makes that Course 2 Difficulty harder.

## Card list

| ID | Title | Severity | Effect | Lasts | Prevented by | Treated or removed by |
|---|---|---:|---|---|---|---|
| CO-001 | Cramp | 4 | No ▶▶▶ | No | Compression Sleeves (slotted) | Salt Tabs (remedy); Strength Training (−1) |
| CO-002 | Cramp | 4 | No ▶▶▶ | No | Compression Sleeves (slotted) | Salt Tabs (remedy); Strength Training (−1) |
| CO-003 | Tight Calf | 3 | ▶▶▶: -⚡ | Yes | Compression Sleeves (slotted) | Compression Sleeves (−2), Banana (−2); Base Miles, Strength Training (−1) |
| CO-004 | Dead Legs | 5 | ▶▶/▶▶▶: -⚡ | Yes | Cushion Trainers | Energy Chews (−2); Long Run (−2); Base Miles (−1) |
| CO-005 | Blister | 3 | ▶▶▶: -⚡ | Yes | Running Socks (slotted) | Running Socks (−2) |
| CO-006 | Blister | 3 | ▶▶▶: -⚡ | Yes | Running Socks (slotted) | Running Socks (−2) |
| CO-007 | Hot Spot | 2 | No extra effect | Yes | Anti-Chafe (slotted) | Anti-Chafe (−2); Form Drills (−1) |
| CO-008 | Hot Spot | 2 | No extra effect | Yes | Anti-Chafe (slotted) | Anti-Chafe (−2); Form Drills (−1) |
| CO-009 | Sore Feet | 4 | Concrete/Asphalt: +2 | Yes | Support Insoles (slotted) | Support Insoles (−2); Form Drills (−1) |
| CO-010 | Dehydrated | 5 | ▶/▶▶/▶▶▶: -⚡ | No | Hydration Belt | Electrolytes (remedy); Water station (remedy) |
| CO-011 | Cold Chills | 5 | ▶▶/▶▶▶: -⚡ | No | Tech Shirt, Weather Shell (slotted) | Weather Shell (−2); Aid station (remedy) |
| CO-012 | Nausea | 4 | Cannot use Fuel (except to remedy Nausea) | No | Long Run | Orange Slice (remedy); Aid station (remedy) |
| CO-013 | Gashed Knee | 4 | Trail: +2 | Yes | Glare Shades | Elastic Wrap (−2); Aid station (remedy) |
| CO-014 | Side Stitch | 3 | ▶▶▶: -⚡ | No | Pace Practice | Sports Drink (remedy); Pace Practice (−2) |
| CO-015 | Twisted Ankle | 7 | Max ▶ | Yes | Trail Shoes | Elastic Wrap (−2); Aid station (−3) |
| CO-016 | Heat Exhaustion | 8 | Max ▶ | No | Singlet, All-Weather Cap | Water Bottle (−2); Aid station (−4) |

"Slotted" means the Gear prevents the Condition only while it is in one of the two Gear slots. Gear with a "−2" entry is attached to the Condition instead and stays committed until the Condition is removed. Training prevents while installed. Fuel used for its treatment branch does not also give +⚡⚡.

## Severity ranks how serious a Condition is

Severity decides which Conditions a runner keeps at the limit and how far a treatment can lower one.

| Severity | Conditions | Meaning |
|---:|---|---|
| 2 | Hot Spot | Minor; always the first dropped at the limit |
| 3 | Tight Calf, Blister, Side Stitch | Minor |
| 4 | Cramp, Sore Feet, Nausea, Gashed Knee | Moderate |
| 5 | Dead Legs, Dehydrated, Cold Chills | Serious |
| 7–8 | Twisted Ankle, Heat Exhaustion | Race-changing; nearly always kept |

## Changes from the printed cards

| ID | Title | Printed Severity | Printed Effect | Working candidate |
|---|---|---:|---|---|
| CO-004 | Dead Legs | 5 | ▶▶/▶▶▶: -→ | ▶▶/▶▶▶: -⚡ |
| CO-007, CO-008 | Hot Spot | 2 | ▶▶/▶▶▶: -→ | No extra effect |
| CO-012 | Nausea | 4 | Cannot use Fuel | Cannot use Fuel (except to remedy Nausea) |
| CO-013 | Gashed Knee | 5 | -→ | Severity 4; Trail: +2 |
| CO-014 | Side Stitch | 3 | ▶▶/▶▶▶: -→ | ▶▶▶: -⚡ |
| CO-016 | Heat Exhaustion | 8 | Maximum Steady | Max ▶ (same effect) |

The printed "−→" (lose 1 movement) effects are gone because the −1 for each untreated Condition replaces them. Simulation results behind these changes: last finish around round 16 at 4–8 players, 98–100% of runners finish, and Gear attachments to treat Conditions rose about eightfold compared with the earlier rules.
