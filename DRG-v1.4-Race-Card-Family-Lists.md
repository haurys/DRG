# v1.4 Race Card Family Lists

> **Out of date.** The current Race Cards are in [DRG-Race-Card-List.pdf](DRG-Race-Card-List.pdf), and the current rules are in [DRG-Rulebook.md](DRG-Rulebook.md). This file is kept for history.

## What this document is

A complete audit of the 108 physical Race cards, including Conditions.

## How to use it

Read the family tables for printed values. The change ledger identifies every v1.4 title edit; the effect text is copied from the current card data.

## Key takeaways

There are 20 Training, 20 Gear, 22 Fuel, 30 Event, and 16 Condition cards. Fourteen physical cards receive title-only changes; Nausea receives a wording-only clarification and three Gear categories are corrected. No printed Effect, Effort, Energy, or Severity changes in this candidate.

> **Working candidate:** the family tables below show the card text used by `simulation/config-working-candidate.json` (`simulation/variants/race_cards-conditions-proposed.json`): Condition prevention and treatment on Gear, Fuel and Training, Elastic Wrap in place of Recovery Sleeves, and the revised Condition cards. The change ledger further down records the earlier v1.4 title edits only. See [Conditions](DRG-Conditions.md).

## Training (20 cards)

An installed Training card can provide its printed Effect immediately. After two complete runner turns, it can instead be sacrificed from its slot for Effort; the Effect ends first. Duplicate titles are separate physical cards.

| ID | Title | Effort | Move Energy | Exact Effect | Course | Pace | Condition | Copies | Title edit | Effect edit |
|---|---|---|---|---|---|---|---|---|---|---|
| TR-001 | Long Run | 7 | 2 | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 | — | Race | Dead Legs, Nausea | 2 | No | No |
| TR-002 | Long Run | 7 | 2 | ▶▶: No -⚡; Prevent Nausea; Dead Legs: -2 | — | Race | Dead Legs, Nausea | 2 | No | No |
| TR-003 | Base Miles | 6 | 1 | Steady: +⚡; Dead Legs/Tight Calf: -1 | — | Steady | — | 1 | No | No |
| TR-004 | Negative Split | 8 | 2 | ▶▶: +⚡ | — | Race | — | 1 | No | No |
| TR-005 | Tempo Run | 6 | 1 | ▶: +⚡ | — | Steady | — | 2 | No | No |
| TR-006 | Tempo Run | 6 | 1 | ▶: +⚡ | — | Steady | — | 2 | No | No |
| TR-007 | Intervals | 8 | 2 | ▶▶▶: +⚡ | — | Push | — | 2 | No | No |
| TR-008 | Intervals | 8 | 2 | ▶▶▶: +⚡ | — | Push | — | 2 | No | No |
| TR-009 | Hill Repeats | 7 | 2 | Incline: -2; Steep Incline: -1 | Incline, Steep Incline | — | — | 2 | No | No |
| TR-010 | Hill Repeats | 7 | 2 | Incline: -2; Steep Incline: -1 | Incline, Steep Incline | — | — | 2 | No | No |
| TR-011 | Strength Training | 5 | 1 | Gut Check: +1; Cramp/Tight Calf: -1 | — | — | — | 2 | No | No |
| TR-012 | Strength Training | 5 | 1 | Gut Check: +1; Cramp/Tight Calf: -1 | — | — | — | 2 | No | No |
| TR-013 | Pace Practice | 6 | 1 | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 | — | Steady | Side Stitch | 2 | Yes | No |
| TR-014 | Pace Practice | 6 | 1 | ▶: No -⚡; Prevent Side Stitch; Side Stitch: -2 | — | Steady | Side Stitch | 2 | Yes | No |
| TR-015 | Trail Runs | 5 | 1 | Trail: +⚡ | Trail | — | — | 2 | Yes | No |
| TR-016 | Trail Runs | 5 | 1 | Trail: +⚡ | Trail | — | — | 2 | Yes | No |
| TR-017 | Form Drills | 4 | 1 | Flat: +⚡; Hot Spot/Sore Feet: -1 | Flat | — | — | 1 | No | No |
| TR-018 | Downhill Practice | 5 | 1 | Descent: -2; Steep Descent: -1 | Descent, Steep Descent | — | — | 1 | No | No |
| TR-019 | Mental Toughness | 9 | 2 | Gut Check: +3 | — | — | — | 2 | No | No |
| TR-020 | Mental Toughness | 9 | 2 | Gut Check: +3 | — | — | — | 2 | No | No |

**What this means:** the table lists every physical ID, including duplicate titles. **Why it matters:** quantities, costs, and target/zone rules can be checked without opening structured data.

## Gear (20 cards)

Equipped Gear occupies one of two normal slots; only one footwear item may be equipped. Compatible Condition attachments are a separate, committed zone and cannot be sacrificed for Movement.

| ID | Title | Effort | Move Energy | Exact Effect | Category | Footwear | Copies | Course | Weather | Condition | Title edit | Effect edit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GE-001 | Road Trainers | 7 | 2 | Asphalt: +⚡ | Footwear | Yes | 2 | Asphalt | — | — | Yes | No |
| GE-002 | Road Trainers | 7 | 2 | Asphalt: +⚡ | Footwear | Yes | 2 | Asphalt | — | — | Yes | No |
| GE-003 | Running Socks | 4 | 1 | Slotted: Prevent Blister; Blister: -2 | Apparel | No | 1 | — | — | Blister | No | No |
| GE-004 | Cushion Trainers | 6 | 1 | ▶: +⚡; Prevent Dead Legs | Footwear | Yes | 1 | — | — | Dead Legs | Yes | No |
| GE-005 | Trail Shoes | 7 | 2 | Trail: +⚡⚡; Prevent Twisted Ankle | Footwear | Yes | 1 | Trail | — | Twisted Ankle | No | No |
| GE-006 | All-Weather Cap | 5 | 1 | No -⚡ Heat/Rain; Prevent Heat Exhaustion | Apparel | No | 1 | — | Heat, Rain | Heat Exhaustion | Yes | No |
| GE-007 | Tempo Trainers | 7 | 2 | ▶/▶▶: +⚡ (5 Rounds) | Footwear | Yes | 1 | — | — | — | Yes | No |
| GE-008 | Tech Shirt | 4 | 1 | No -⚡ Cold/Heat; Prevent Cold Chills | Apparel | No | 1 | — | Cold, Heat | Cold Chills | No | No |
| GE-009 | Split Shorts | 5 | 1 | ▶: +⚡ | Apparel | No | 1 | — | — | — | Yes | No |
| GE-010 | Glare Shades | 4 | 1 | No -⚡ Sun; Prevent Gashed Knee | Accessory | No | 1 | — | Sun | Gashed Knee | Yes | No |
| GE-011 | Carbon Racers | 8 | 2 | ▶▶/▶▶▶: +⚡⚡ (3 Rounds) | Footwear | Yes | 1 | — | — | — | No | No |
| GE-012 | Hydration Belt | 6 | 1 | +⚡ at Water; Prevent Dehydrated | Accessory | No | 1 | — | — | Dehydrated | No | No |
| GE-013 | Weather Shell | 6 | 1 | No -⚡ Cold/Rain/Wind; Slotted: Prevent Cold Chills; Cold Chills: -2 | Accessory | No | 1 | — | Cold, Rain, Wind | Cold Chills | Yes | No |
| GE-014 | Anti-Chafe | 5 | 1 | Slotted: Prevent Hot Spot; Hot Spot: -2 | Support | No | 1 | — | — | Hot Spot | No | No |
| GE-015 | Singlet | 5 | 1 | No -⚡ Heat; Prevent Heat Exhaustion | Support | No | 1 | — | Heat | Heat Exhaustion | No | No |
| GE-016 | Pace Watch | 8 | 2 | +⚡ (2 Rounds) | Technology | No | 1 | — | — | — | Yes | No |
| GE-017 | Elastic Wrap | 5 | 1 | Twisted Ankle or Gashed Knee: -2 | Technology | No | 1 | — | — | Twisted Ankle, Gashed Knee | No | No |
| GE-018 | Pace Band | 6 | 1 | Gut Check: +2 | Technology | No | 1 | — | — | — | No | No |
| GE-019 | Compression Sleeves | 5 | 1 | Slotted: Prevent Cramp/Tight Calf; Tight Calf: -2 | Support | No | 1 | — | — | Cramp, Tight Calf | No | No |
| GE-020 | Support Insoles | 6 | 1 | Concrete: +⚡; Slotted: Prevent Sore Feet; Sore Feet: -2 | Support | No | 1 | Concrete | — | Sore Feet | Yes | No |

**Gear metadata:** `is_footwear` alone enforces the one-footwear rule. The broad `category` column is descriptive. Running Socks (GE-003) is Apparel and not footwear; Tempo Trainers (GE-007) and Carbon Racers (GE-011) are Footwear. No Apparel/Accessory/Support/Technology limit is created.

**What this means:** the table lists every physical ID, including duplicate titles. **Why it matters:** quantities, costs, and target/zone rules can be checked without opening structured data.

## Fuel (22 cards)

Fuel Effects use Treat/Prepare. Nausea blocks Effect use, including remedy; it never blocks otherwise legal Movement use. Choice cards grant Energy **or** the named remedy/reduction, never both.

| ID | Title | Effort | Move Energy | Exact Effect | Energy branch | Remedy target | Strict OR | Nausea |
|---|---|---|---|---|---|---|---|---|
| FU-001 | Energy Gel | 3 | 0 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |
| FU-002 | Energy Gel | 5 | 1 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |
| FU-003 | Energy Gel | 7 | 2 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |
| FU-004 | Energy Chews | 4 | 1 | +⚡⚡ or Dead Legs: -2 | 2 | Dead Legs | Yes | Effect blocked; Movement legal |
| FU-005 | Energy Chews | 6 | 1 | +⚡⚡ or Dead Legs: -2 | 2 | Dead Legs | Yes | Effect blocked; Movement legal |
| FU-006 | Banana | 3 | 0 | +⚡⚡ or Tight Calf: -2 | 2 | Tight Calf | Yes | Effect blocked; Movement legal |
| FU-007 | Banana | 5 | 1 | +⚡⚡ or Tight Calf: -2 | 2 | Tight Calf | Yes | Effect blocked; Movement legal |
| FU-008 | Snack Bar | 4 | 1 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |
| FU-009 | Snack Bar | 7 | 2 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |
| FU-010 | Water Bottle | 2 | 0 | +⚡⚡ or Heat Exhaustion: -2 | 2 | Heat Exhaustion | Yes | Effect blocked; Movement legal |
| FU-011 | Water Bottle | 4 | 1 | +⚡⚡ or Heat Exhaustion: -2 | 2 | Heat Exhaustion | Yes | Effect blocked; Movement legal |
| FU-012 | Water Bottle | 6 | 1 | +⚡⚡ or Heat Exhaustion: -2 | 2 | Heat Exhaustion | Yes | Effect blocked; Movement legal |
| FU-013 | Sports Drink | 3 | 0 | +⚡⚡ or Remedy Side Stitch | 2 | Side Stitch | Yes | Effect blocked; Movement legal |
| FU-014 | Sports Drink | 5 | 1 | +⚡⚡ or Remedy Side Stitch | 2 | Side Stitch | Yes | Effect blocked; Movement legal |
| FU-015 | Sports Drink | 7 | 2 | +⚡⚡ or Remedy Side Stitch | 2 | Side Stitch | Yes | Effect blocked; Movement legal |
| FU-016 | Electrolytes | 4 | 1 | +⚡⚡ or Remedy Dehydrated | 2 | Dehydrated | Yes | Effect blocked; Movement legal |
| FU-017 | Electrolytes | 6 | 1 | +⚡⚡ or Remedy Dehydrated | 2 | Dehydrated | Yes | Effect blocked; Movement legal |
| FU-018 | Electrolytes | 8 | 2 | +⚡⚡ or Remedy Dehydrated | 2 | Dehydrated | Yes | Effect blocked; Movement legal |
| FU-019 | Salt Tabs | 5 | 1 | +⚡⚡ or Remedy Cramp | 2 | Cramp | Yes | Effect blocked; Movement legal |
| FU-020 | Salt Tabs | 7 | 2 | +⚡⚡ or Remedy Cramp | 2 | Cramp | Yes | Effect blocked; Movement legal |
| FU-021 | Orange Slice | 3 | 0 | +⚡⚡ or Remedy Nausea (usable with Nausea) | 2 | Nausea | Yes | Remedy Nausea allowed; Movement legal |
| FU-022 | Gummy Bears | 8 | 2 | +⚡⚡ | 2 | — | No | Effect blocked; Movement legal |

**What this means:** the table lists every physical ID, including duplicate titles. **Why it matters:** quantities, costs, and target/zone rules can be checked without opening structured data.

## Event (30 cards)

Events use Effect mode during Movement or printed Effort in Movement mode, never both. An Effect requiring another runner is filtered out when no eligible active target exists; Movement mode remains possible. Staged OTHER Events respect Target Lock.

| ID | Title | Effort | Move Energy | Exact Effect | Target class | Target required | Duration | Behavior |
|---|---|---|---|---|---|---|---|---|
| EV-001 | Headwind | 5 | 1 | Runner -→ | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-002 | Headwind | 7 | 2 | Runner -→ | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-003 | Tailwind | 4 | 1 | +→ | SELF | No | immediate/current | direct |
| EV-004 | Tailwind | 6 | 1 | +→ | SELF | No | immediate/current | direct |
| EV-005 | Sudden Rain | 5 | 1 | Difficulty +1 (4 Rounds) | COURSE / GLOBAL STATE | No | see Effect | staged |
| EV-006 | Hot Spell | 6 | 1 | -⚡ (1 Round) | SELF (staged Global timing) | No | 1 round(s) | staged |
| EV-007 | Cool Breeze | 4 | 1 | +⚡ | SELF | No | immediate/current | direct |
| EV-008 | Sun Break | 3 | 0 | +→ | SELF | No | immediate/current | direct |
| EV-009 | Congestion | 4 | 1 | -→ | SELF | No | immediate/current | direct |
| EV-010 | Cold Snap | 6 | 1 | -⚡ (1 Round) | SELF (staged Global timing) | No | 1 round(s) | staged |
| EV-011 | Potholes | 5 | 1 | Runner -→ or -⚡ | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-012 | Potholes | 7 | 2 | Runner -→ or -⚡ | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-013 | Clear Road | 7 | 2 | +→ | SELF | No | immediate/current | direct |
| EV-014 | Good Line | 4 | 1 | Ignore Difficulty | SELF | No | immediate/current | direct |
| EV-015 | Crowd Support | 5 | 1 | +⚡; Runner +⚡ | OTHER ACTIVE RUNNER | Yes | immediate/current | direct |
| EV-016 | Crowd Support | 7 | 2 | +⚡; Runner +⚡ | OTHER ACTIVE RUNNER | Yes | immediate/current | direct |
| EV-017 | Tough Decision | 6 | 1 | Cycle 2 Cards | SELF | No | immediate/current | direct |
| EV-018 | High Five | 3 | 0 | +⚡; Runner +⚡ | PACK MEMBER if packed; OTHER ACTIVE RUNNER if solo | Yes | immediate/current | direct |
| EV-019 | Friendly Rival | 7 | 2 | +→; Runner +→ | OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-020 | Helpful Runner | 5 | 1 | Runner +⚡ | OTHER ACTIVE RUNNER | Yes | immediate/current | direct |
| EV-021 | Second Wind | 8 | 2 | +⚡⚡⚡ | SELF | No | immediate/current | direct |
| EV-022 | Second Wind | 9 | 2 | +⚡⚡⚡ | SELF | No | immediate/current | direct |
| EV-023 | Perfect Rhythm | 10 | 2 | ++→ | SELF | No | immediate/current | direct |
| EV-024 | Feeling Good | 6 | 1 | +⚡⚡ | SELF | No | immediate/current | direct |
| EV-025 | Wild Goose Chase | 8 | 2 | Runner -→ or -⚡ | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |
| EV-026 | Porta-Potty | 4 | 1 | -→; +⚡⚡ | SELF | No | immediate/current | direct |
| EV-027 | Dog Escort | 6 | 1 | +→ | SELF | No | immediate/current | direct |
| EV-028 | Funny Sign | 3 | 0 | +⚡ | SELF | No | immediate/current | direct |
| EV-029 | Free Donut | 2 | 0 | +⚡ | SELF | No | immediate/current | direct |
| EV-030 | Untied Lace | 5 | 1 | Runner -→; No Pack (1 Round) | OPPONENT / OTHER ACTIVE RUNNER | Yes | next round | staged |

**What this means:** the table lists every physical ID, including duplicate titles. **Why it matters:** quantities, costs, and target/zone rules can be checked without opening structured data.

## Condition (16 cards)

Base Severity is printed. Current Severity falls through permanent treatment; Effective Severity is Current minus temporary suppression, floored at zero. Persistent Conditions can remain at zero. Attachments remain committed until the Condition itself is removed.

| ID | Title | Base Severity | Exact Effect | Pace | Course | Remedy/relief | Water | Aid | Persistent | Attachment |
|---|---|---|---|---|---|---|---|---|---|---|
| CO-001 | Cramp | 4 | No ▶▶▶ | Push | — | Salt Tabs (remedy); Strength Training (−1); prevented by Compression Sleeves (slotted) | No | No | No | Committed until complete removal |
| CO-002 | Cramp | 4 | No ▶▶▶ | Push | — | Salt Tabs (remedy); Strength Training (−1); prevented by Compression Sleeves (slotted) | No | No | No | Committed until complete removal |
| CO-003 | Tight Calf | 3 | ▶▶▶: -⚡ | Push | — | Compression Sleeves (−2), Banana (−2); Base Miles, Strength Training (−1); prevented by Compression Sleeves (slotted) | No | No | Yes | Committed until complete removal |
| CO-004 | Dead Legs | 5 | ▶▶/▶▶▶: -⚡ | Race, Push | — | Energy Chews (−2); Long Run (−2); Base Miles (−1); prevented by Cushion Trainers | No | No | Yes | Committed until complete removal |
| CO-005 | Blister | 3 | ▶▶▶: -⚡ | Push | — | Running Socks (−2); prevented by Running Socks (slotted) | No | No | Yes | Committed until complete removal |
| CO-006 | Blister | 3 | ▶▶▶: -⚡ | Push | — | Running Socks (−2); prevented by Running Socks (slotted) | No | No | Yes | Committed until complete removal |
| CO-007 | Hot Spot | 2 | No extra effect | — | — | Anti-Chafe (−2); Form Drills (−1); prevented by Anti-Chafe (slotted) | No | No | Yes | Committed until complete removal |
| CO-008 | Hot Spot | 2 | No extra effect | — | — | Anti-Chafe (−2); Form Drills (−1); prevented by Anti-Chafe (slotted) | No | No | Yes | Committed until complete removal |
| CO-009 | Sore Feet | 4 | Concrete/Asphalt: +2 | — | Concrete/Asphalt | Support Insoles (−2); Form Drills (−1); prevented by Support Insoles (slotted) | No | No | Yes | Committed until complete removal |
| CO-010 | Dehydrated | 5 | ▶/▶▶/▶▶▶: -⚡ | Steady, Race, Push | — | Electrolytes (remedy); Water station (remedy); prevented by Hydration Belt | Yes | No | No | Committed until complete removal |
| CO-011 | Cold Chills | 5 | ▶▶/▶▶▶: -⚡ | Race, Push | — | Weather Shell (−2); Aid station (remedy); prevented by Tech Shirt, Weather Shell (slotted) | No | Yes | No | Committed until complete removal |
| CO-012 | Nausea | 4 | Cannot use Fuel (except to remedy Nausea) | — | — | Orange Slice (remedy); Aid station (remedy); prevented by Long Run | No | Yes | No | Committed until complete removal |
| CO-013 | Gashed Knee | 4 | Trail: +2 | — | Trail | Elastic Wrap (−2); Aid station (remedy); prevented by Glare Shades | No | Yes | Yes | Committed until complete removal |
| CO-014 | Side Stitch | 3 | ▶▶▶: -⚡ | Push | — | Sports Drink (remedy); Pace Practice (−2); prevented by Pace Practice | No | No | No | Committed until complete removal |
| CO-015 | Twisted Ankle | 7 | Max ▶ | Steady | — | Elastic Wrap (−2); Aid station (−3); prevented by Trail Shoes | No | Yes | Yes | Committed until complete removal |
| CO-016 | Heat Exhaustion | 8 | Max ▶ | Steady | — | Water Bottle (−2); Aid station (−4); prevented by Singlet, All-Weather Cap | No | Yes | No | Committed until complete removal |

**What this means:** the table lists every physical ID, including duplicate titles. **Why it matters:** quantities, costs, and target/zone rules can be checked without opening structured data.

## Family totals and distribution

| Family | Count | Share of 108 |
|---|---|---|
| Training | 20 | 18.5% |
| Gear | 20 | 18.5% |
| Fuel | 22 | 20.4% |
| Event | 30 | 27.8% |
| Condition | 16 | 14.8% |

## v1.3.2 → v1.4 card change ledger

| ID | Old title | New title | Old Effect | New Effect | Class | Reason |
|---|---|---|---|---|---|---|
| TR-013 | Pacing Practice | Pace Practice | ▶: No -⚡; Side Stitch: -2 | ▶: No -⚡; Side Stitch: -2 | TITLE ONLY | Natural running title |
| TR-014 | Pacing Practice | Pace Practice | ▶: No -⚡; Side Stitch: -2 | ▶: No -⚡; Side Stitch: -2 | TITLE ONLY | Natural running title |
| TR-015 | Trail Training | Trail Runs | Trail: +⚡ | Trail: +⚡ | TITLE ONLY | Natural running title |
| TR-016 | Trail Training | Trail Runs | Trail: +⚡ | Trail: +⚡ | TITLE ONLY | Natural running title |
| GE-001 | Running Shoes | Road Trainers | Asphalt: +⚡ | Asphalt: +⚡ | TITLE ONLY | Natural running title |
| GE-002 | Running Shoes | Road Trainers | Asphalt: +⚡ | Asphalt: +⚡ | TITLE ONLY | Natural running title |
| GE-003 | Running Socks | Running Socks | Blister: -2 | Blister: -2 | METADATA / CATEGORY CORRECTION | Align descriptive metadata with established one-footwear legality |
| GE-004 | Cushioned Shoes | Cushion Trainers | ▶: +⚡ | ▶: +⚡ | TITLE ONLY | Natural running title |
| GE-006 | Running Cap | All-Weather Cap | No -⚡ for Heat/Rain | No -⚡ for Heat/Rain | TITLE ONLY | Natural running title |
| GE-007 | Tempo Shoes | Tempo Trainers | ▶/▶▶: +⚡ (5 Rounds) | ▶/▶▶: +⚡ (5 Rounds) | TITLE ONLY + METADATA / CATEGORY CORRECTION | Natural running title and descriptive footwear metadata aligned |
| GE-009 | Running Shorts | Split Shorts | ▶: +⚡ | ▶: +⚡ | TITLE ONLY | Natural running title |
| GE-010 | Sunglasses | Glare Shades | No -⚡ | No -⚡ | TITLE ONLY | Natural running title |
| GE-011 | Carbon Racers | Carbon Racers | ▶▶/▶▶▶: +⚡⚡ (3 Rounds) | ▶▶/▶▶▶: +⚡⚡ (3 Rounds) | METADATA / CATEGORY CORRECTION | Align descriptive metadata with established one-footwear legality |
| GE-013 | Running Jacket | Weather Shell | No -⚡ for Cold/Rain/Wind | No -⚡ for Cold/Rain/Wind | TITLE ONLY | Natural running title |
| GE-016 | GPS Watch | Pace Watch | +⚡ (2 Rounds) | +⚡ (2 Rounds) | TITLE ONLY | Natural running title |
| GE-020 | Insoles | Support Insoles | Concrete: +⚡ | Concrete: +⚡ | TITLE ONLY | Natural running title |
| CO-012 | Nausea | Nausea | No Fuel Allowed | Cannot use Fuel | WORDING ONLY | Concise printed wording; Fuel Effect remains blocked, Movement remains legal |

The other **91 physical cards** have **NO CHANGE** to title, printed Effect, or descriptive category. All 20 Gear cards now carry explicit `is_footwear`; six shoe IDs are true and 14 other Gear IDs are false. `is_footwear` is the one gameplay metadata correction, preserving prior legal equipment outcomes. There are no **MECHANICAL EFFECT CHANGE** or duplicate-diversification entries. No card was added, and all printed Effort, Energy and Severity values are unchanged.

## What works well / what needs attention

The stable 108-card structure supports comparison with v1.3.2. Dirt and Grass coverage, Rolling terrain, and uneven footing merit later observation; the inventory alone establishes no failed race or justified mechanical adjustment.
