# Race cards — frozen redesign

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

> **Working candidate:** this list shows the card text used by `simulation/config-working-candidate.json` (`simulation/variants/race_cards-conditions-proposed.json`). The printed-baseline data in `data/race_cards.json` and its mirror `data/Race-Cards.md` are unchanged.

Exactly 108 physical IDs: Training 20, Gear 20, Fuel 22, Event 30, Condition 16.

Movement cost: Effort 1–3 = 0; 4–6 = ⚡ (1); 7+ = ⚡⚡ (2). Condition cards print Severity, not Effort.

| ID | Family | Title | Effort / Severity | Movement cost | Effect |
|---|---|---|---:|---:|---|
| TR-001 | Training | Long Run | 7 | ⚡⚡ (2) | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 |
| TR-002 | Training | Long Run | 7 | ⚡⚡ (2) | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 |
| TR-003 | Training | Base Miles | 6 | ⚡ (1) | Steady: +⚡; Dead Legs/Tight Calf: -1 |
| TR-004 | Training | Negative Split | 8 | ⚡⚡ (2) | ▶▶: +⚡ |
| TR-005 | Training | Tempo Run | 6 | ⚡ (1) | ▶: +⚡ |
| TR-006 | Training | Tempo Run | 6 | ⚡ (1) | ▶: +⚡ |
| TR-007 | Training | Intervals | 8 | ⚡⚡ (2) | ▶▶▶: +⚡ |
| TR-008 | Training | Intervals | 8 | ⚡⚡ (2) | ▶▶▶: +⚡ |
| TR-009 | Training | Hill Repeats | 7 | ⚡⚡ (2) | Incline: -2; Steep Incline: -1 |
| TR-010 | Training | Hill Repeats | 7 | ⚡⚡ (2) | Incline: -2; Steep Incline: -1 |
| TR-011 | Training | Strength Training | 5 | ⚡ (1) | Gut Check: +1; Cramp/Tight Calf: -1 |
| TR-012 | Training | Strength Training | 5 | ⚡ (1) | Gut Check: +1; Cramp/Tight Calf: -1 |
| TR-013 | Training | Pace Practice | 6 | ⚡ (1) | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 |
| TR-014 | Training | Pace Practice | 6 | ⚡ (1) | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 |
| TR-015 | Training | Trail Runs | 5 | ⚡ (1) | Trail: +⚡ |
| TR-016 | Training | Trail Runs | 5 | ⚡ (1) | Trail: +⚡ |
| TR-017 | Training | Form Drills | 4 | ⚡ (1) | Flat: +⚡; Hot Spot/Sore Feet: -1 |
| TR-018 | Training | Downhill Practice | 5 | ⚡ (1) | Descent: -2; Steep Descent: -1 |
| TR-019 | Training | Mental Toughness | 9 | ⚡⚡ (2) | Gut Check: +3 |
| TR-020 | Training | Mental Toughness | 9 | ⚡⚡ (2) | Gut Check: +3 |
| GE-001 | Gear | Road Trainers | 7 | ⚡⚡ (2) | Asphalt: +⚡ |
| GE-002 | Gear | Road Trainers | 7 | ⚡⚡ (2) | Asphalt: +⚡ |
| GE-003 | Gear | Running Socks | 4 | ⚡ (1) | Slotted: Prevent Blister; Blister: -2 |
| GE-004 | Gear | Cushion Trainers | 6 | ⚡ (1) | ▶: +⚡; Prevent Dead Legs |
| GE-005 | Gear | Trail Shoes | 7 | ⚡⚡ (2) | Trail: +⚡⚡; Prevent Twisted Ankle |
| GE-006 | Gear | All-Weather Cap | 5 | ⚡ (1) | No -⚡ Heat/Rain; Prevent Heat Exhaustion |
| GE-007 | Gear | Tempo Trainers | 7 | ⚡⚡ (2) | ▶/▶▶: +⚡ (5 Rounds) |
| GE-008 | Gear | Tech Shirt | 4 | ⚡ (1) | No -⚡ Cold/Heat; Prevent Cold Chills |
| GE-009 | Gear | Split Shorts | 5 | ⚡ (1) | ▶: +⚡ |
| GE-010 | Gear | Glare Shades | 4 | ⚡ (1) | No -⚡ Sun; Prevent Gashed Knee |
| GE-011 | Gear | Carbon Racers | 8 | ⚡⚡ (2) | ▶▶/▶▶▶: +⚡⚡ (3 Rounds) |
| GE-012 | Gear | Hydration Belt | 6 | ⚡ (1) | +⚡ at Water; Prevent Dehydrated |
| GE-013 | Gear | Weather Shell | 6 | ⚡ (1) | No -⚡ Cold/Rain/Wind; Slotted: Prevent Cold Chills; Cold Chills: -2 |
| GE-014 | Gear | Anti-Chafe | 5 | ⚡ (1) | Slotted: Prevent Hot Spot; Hot Spot: -2 |
| GE-015 | Gear | Singlet | 5 | ⚡ (1) | No -⚡ Heat; Prevent Heat Exhaustion |
| GE-016 | Gear | Pace Watch | 8 | ⚡⚡ (2) | +⚡ (2 Rounds) |
| GE-017 | Gear | Elastic Wrap | 5 | ⚡ (1) | Twisted Ankle or Gashed Knee: -2 |
| GE-018 | Gear | Pace Band | 6 | ⚡ (1) | Gut Check: +2 |
| GE-019 | Gear | Compression Sleeves | 5 | ⚡ (1) | Slotted: Prevent Cramp/Tight Calf; Tight Calf: -2 |
| GE-020 | Gear | Support Insoles | 6 | ⚡ (1) | Concrete: +⚡; Slotted: Prevent Sore Feet; Sore Feet: -2 |
| FU-001 | Fuel | Energy Gel | 3 | — | +⚡⚡ |
| FU-002 | Fuel | Energy Gel | 5 | ⚡ (1) | +⚡⚡ |
| FU-003 | Fuel | Energy Gel | 7 | ⚡⚡ (2) | +⚡⚡ |
| FU-004 | Fuel | Energy Chews | 4 | ⚡ (1) | +⚡⚡ or Dead Legs: -2 |
| FU-005 | Fuel | Energy Chews | 6 | ⚡ (1) | +⚡⚡ or Dead Legs: -2 |
| FU-006 | Fuel | Banana | 3 | — | +⚡⚡ or Tight Calf: -2 |
| FU-007 | Fuel | Banana | 5 | ⚡ (1) | +⚡⚡ or Tight Calf: -2 |
| FU-008 | Fuel | Snack Bar | 4 | ⚡ (1) | +⚡⚡ |
| FU-009 | Fuel | Snack Bar | 7 | ⚡⚡ (2) | +⚡⚡ |
| FU-010 | Fuel | Water Bottle | 2 | — | +⚡⚡ or Heat Exhaustion: -2 |
| FU-011 | Fuel | Water Bottle | 4 | ⚡ (1) | +⚡⚡ or Heat Exhaustion: -2 |
| FU-012 | Fuel | Water Bottle | 6 | ⚡ (1) | +⚡⚡ or Heat Exhaustion: -2 |
| FU-013 | Fuel | Sports Drink | 3 | — | +⚡⚡ or Remedy Side Stitch |
| FU-014 | Fuel | Sports Drink | 5 | ⚡ (1) | +⚡⚡ or Remedy Side Stitch |
| FU-015 | Fuel | Sports Drink | 7 | ⚡⚡ (2) | +⚡⚡ or Remedy Side Stitch |
| FU-016 | Fuel | Electrolytes | 4 | ⚡ (1) | +⚡⚡ or Remedy Dehydrated |
| FU-017 | Fuel | Electrolytes | 6 | ⚡ (1) | +⚡⚡ or Remedy Dehydrated |
| FU-018 | Fuel | Electrolytes | 8 | ⚡⚡ (2) | +⚡⚡ or Remedy Dehydrated |
| FU-019 | Fuel | Salt Tabs | 5 | ⚡ (1) | +⚡⚡ or Remedy Cramp |
| FU-020 | Fuel | Salt Tabs | 7 | ⚡⚡ (2) | +⚡⚡ or Remedy Cramp |
| FU-021 | Fuel | Orange Slice | 3 | — | +⚡⚡ or Remedy Nausea (usable with Nausea) |
| FU-022 | Fuel | Gummy Bears | 8 | ⚡⚡ (2) | +⚡⚡ |
| EV-001 | Event | Headwind | 5 | ⚡ (1) | Runner -→ |
| EV-002 | Event | Headwind | 7 | ⚡⚡ (2) | Runner -→ |
| EV-003 | Event | Tailwind | 4 | ⚡ (1) | +→ |
| EV-004 | Event | Tailwind | 6 | ⚡ (1) | +→ |
| EV-005 | Event | Sudden Rain | 5 | ⚡ (1) | Difficulty +1 (4 Rounds) |
| EV-006 | Event | Hot Spell | 6 | ⚡ (1) | -⚡ (1 Round) |
| EV-007 | Event | Cool Breeze | 4 | ⚡ (1) | +⚡ |
| EV-008 | Event | Sun Break | 3 | — | +→ |
| EV-009 | Event | Congestion | 4 | ⚡ (1) | -→ |
| EV-010 | Event | Cold Snap | 6 | ⚡ (1) | -⚡ (1 Round) |
| EV-011 | Event | Potholes | 5 | ⚡ (1) | Runner -→ or -⚡ |
| EV-012 | Event | Potholes | 7 | ⚡⚡ (2) | Runner -→ or -⚡ |
| EV-013 | Event | Clear Road | 7 | ⚡⚡ (2) | +→ |
| EV-014 | Event | Good Line | 4 | ⚡ (1) | Ignore Difficulty |
| EV-015 | Event | Crowd Support | 5 | ⚡ (1) | +⚡; Runner +⚡ |
| EV-016 | Event | Crowd Support | 7 | ⚡⚡ (2) | +⚡; Runner +⚡ |
| EV-017 | Event | Tough Decision | 6 | ⚡ (1) | Cycle 2 Cards |
| EV-018 | Event | High Five | 3 | — | +⚡; Runner +⚡ |
| EV-019 | Event | Friendly Rival | 7 | ⚡⚡ (2) | +→; Runner +→ |
| EV-020 | Event | Helpful Runner | 5 | ⚡ (1) | Runner +⚡ |
| EV-021 | Event | Second Wind | 8 | ⚡⚡ (2) | +⚡⚡⚡ |
| EV-022 | Event | Second Wind | 9 | ⚡⚡ (2) | +⚡⚡⚡ |
| EV-023 | Event | Perfect Rhythm | 10 | ⚡⚡ (2) | ++→ |
| EV-024 | Event | Feeling Good | 6 | ⚡ (1) | +⚡⚡ |
| EV-025 | Event | Wild Goose Chase | 8 | ⚡⚡ (2) | Runner -→ or -⚡ |
| EV-026 | Event | Porta-Potty | 4 | ⚡ (1) | -→; +⚡⚡ |
| EV-027 | Event | Dog Escort | 6 | ⚡ (1) | +→ |
| EV-028 | Event | Funny Sign | 3 | — | +⚡ |
| EV-029 | Event | Free Donut | 2 | — | +⚡ |
| EV-030 | Event | Untied Lace | 5 | ⚡ (1) | Runner -→; No Pack (1 Round) |
| CO-001 | Condition | Cramp | 4 | — | No ▶▶▶ |
| CO-002 | Condition | Cramp | 4 | — | No ▶▶▶ |
| CO-003 | Condition | Tight Calf | 3 | — | ▶▶▶: -⚡ |
| CO-004 | Condition | Dead Legs | 5 | — | ▶▶/▶▶▶: -⚡ |
| CO-005 | Condition | Blister | 3 | — | ▶▶▶: -⚡ |
| CO-006 | Condition | Blister | 3 | — | ▶▶▶: -⚡ |
| CO-007 | Condition | Hot Spot | 2 | — | No extra effect |
| CO-008 | Condition | Hot Spot | 2 | — | No extra effect |
| CO-009 | Condition | Sore Feet | 4 | — | Concrete/Asphalt: +2 |
| CO-010 | Condition | Dehydrated | 5 | — | ▶/▶▶/▶▶▶: -⚡ |
| CO-011 | Condition | Cold Chills | 5 | — | ▶▶/▶▶▶: -⚡ |
| CO-012 | Condition | Nausea | 4 | — | Cannot use Fuel (except to remedy Nausea) |
| CO-013 | Condition | Gashed Knee | 4 | — | Trail: +2 |
| CO-014 | Condition | Side Stitch | 3 | — | ▶▶▶: -⚡ |
| CO-015 | Condition | Twisted Ankle | 7 | — | Max ▶ |
| CO-016 | Condition | Heat Exhaustion | 8 | — | Max ▶ |
