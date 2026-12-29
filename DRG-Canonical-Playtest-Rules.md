> **Superseded for play.** The current rules are in the [Rulebook](DRG-Rulebook.md), with the cards in [Draft Card Set](DRG-Draft-Card-Set.md). This document is kept as design history and as the reference for the earlier simulator settings; where the two differ, the Rulebook wins.

> **Working candidate:** the current design candidate is `simulation/config-working-candidate.json`. Its rules are in [Working candidate rules](#working-candidate-rules) below and take precedence over any conflicting rule later in this document, including the Stage 3 and Stage 2R notes.

> **Stage 3 improvement candidate override:** The frozen text below records earlier rules. The active candidate draws up to two normal Race cards at Replenishment without exceeding six. One Treat/Prepare opportunity may occur before or after the combined Movement action. Movement must include at least one card, and completed payment, distance, Events, milestones, and Gut Checks cannot be changed retroactively. Finish or failed Marathon Gut Check interrupts the turn before post-Movement Treat/Prepare. Slot Movement may vacate a slot for a replacement installed afterward; the replacement begins its installation clock then. The Stage 2R Pace and Stopped Runner override still applies.

> **Stage 2R improvement candidate:** The frozen Pace table and Energy ceiling below document the earlier approved production baseline. For this candidate, the active shared Pace card has Steady +1/1 Energy, Race +2/2, and Push +3/3; there is no playable Easy. Stored Energy has no maximum. A runner unable to pay any ordinary Movement combination after Replenish and eligible Treat + Movement becomes Stopped without Pace or Pack preservation. The next turn attempts ordinary Movement, then Will for an exact shortfall, then one voluntary useful accepted exchange; an accepted exchange grants one final runner-turn. Failure causes DNF — Energy Exhaustion. Gut recovery is separate. See [candidate Pace card](data/Pace.md).

# Downtown Running Game — Canonical Playtest Rules

Status: **current v1.4 candidate for designer review**; v1.3.2 is the committed baseline. This Markdown remains the human-readable authority. The live race path in `engine/simulate.py` is synchronized for the integrated systems covered by bounded end-to-end tests; files under `output/` remain historical until the authorized single deterministic marathon audit. See [Rules Review](DRG-Rules-Review.md) for unresolved non-blocking physical-game questions and documented simulator policies.

## Working candidate rules

These rules are set in `simulation/config-working-candidate.json` and override the conflicting rules elsewhere in this document. Everything not listed here (turn order, two card plays, Treat/Prepare, Packs, Will, Gut Checks, stations, Finish) works as written below. Simulation results with these rules: the last runner finishes around round 16 at 4–8 players, and 98–100% of runners finish.

### Setup

- **Starting Energy: 18.** There is no maximum; Energy never goes below 0.
- **Starting hand: 6 cards.** At Replenish, draw up to **two** normal Race cards without going over six.
- **Race Day Forecast.** Before the race, draw one Forecast card at random and reveal it. It sets the weather for the whole race (see [Race Day Forecast](#race-day-forecast)).
- **Card set:** the 108 Race cards with the working-candidate text in [Training](DRG-Training.md), [Gear](DRG-Gear.md), [Fuel](DRG-Fuel.md) and [Conditions](DRG-Conditions.md) (`simulation/variants/race_cards-conditions-proposed.json`).

### Pace

| Pace | Movement bonus | Energy | When you can choose it |
|---|---:|---|---|
| Easy ▷ | +0 | **Gain 1 ⚡** | Only at 3 Energy or less, or when no other Pace is legal |
| Steady ▶ | +1 | 0 | Any time |
| Race ▶▶ | +3 | 1 ⚡ | Any time |
| Push ▶▶▶ | +4 | 2 ⚡ | Any time |

Pack preservation, Training and Gear still reduce the Pace Energy cost as written, to a minimum of 0. Condition Effects that add Energy at a Pace still apply.

### Movement

**Movement Result = Effort from your one or two Movement cards + Pace bonus + installed bonuses + Event bonuses − Course Difficulty − 1 for each untreated Condition.**

- **Each 1 of Movement Result moves one quarter-mile space.** This replaces the two-Effort-per-quarter-mile table under Effort, Movement, and Course. At each one-mile boundary, spend 1 Movement Result per quarter-mile already moved and adjust the remainder by the change in Difficulty, as written below.
- **Course Difficulty is the number printed on the card, from 1 to 6.** It is no longer halved.
- **Installed Training: +1 each.** Each installed Training card adds +1 to the Movement Result, in addition to its printed Effect.
- **Equipped Gear: +1 each, up to the Difficulty.** Each equipped Gear card cancels 1 Difficulty on the mile where Movement starts, but never more than that mile's Difficulty. Attached Gear does not count.
- **Movement card Energy cost:** Effort 1–3 costs 0, 4–6 costs 1 ⚡, 7+ costs 2 ⚡⚡ (unchanged).
- Direct Movement (→) from Events still applies after the Movement Result. Condition cards no longer print → effects.

### Conditions

- **At most three active Conditions.** When a fourth is drawn, discard the one with the lowest Severity. If the new one ties for lowest, discard it and keep the existing three. Gear attached to a discarded Condition is discarded with it.
- **−1 Movement Result for each untreated Condition.** A Condition is treated once Gear is attached to it, or Fuel, Training or a station has lowered its Severity. It does not have to reach 0.
- **Every Condition can be prevented and treated.** Prevention works while the card is in a Gear slot or installed Training slot: the drawn Condition is discarded and you draw a replacement. Aid also removes Cold Chills.
- **Revised cards:** Dead Legs ▶▶/▶▶▶: −⚡; Side Stitch ▶▶▶: −⚡; Hot Spot has no extra effect; Gashed Knee is Severity 4 with Trail: +2; Recovery Sleeves becomes Elastic Wrap (Twisted Ankle or Gashed Knee: −2).

The full card list, Severity ranking and prevention/treatment table are in [Conditions](DRG-Conditions.md).

### Race Day Forecast

Draw one of the eight Forecast cards at random before the race. Weather costs each runner **1 Energy at each Water station** (miles 4, 8, 12, 16, 20 and 24) while it applies. Equipped Gear that protects against that weather blocks the loss; some Forecasts also raise a Condition's Severity by 1 when it is drawn.

| Forecast | Weather | Effect |
|---|---|---|
| Perfect Day | — | No weather. |
| Cool & Clear | — | No weather. |
| Warm & Sunny | Sun | −⚡ at each Water station. Heat Exhaustion +1 Severity. |
| Hot & Humid | Heat | −⚡ at each Water station. Heat Exhaustion and Dehydrated +1 Severity. |
| Late-Day Heat | Heat | From mile 13, −⚡ at each Water station. |
| Cold & Rainy | Rain | −⚡ at each Water station. Cold Chills +1 Severity. |
| Frigid Start | Cold | Through mile 12, −⚡ at each Water station. Cold Chills +1 Severity. |
| Blustery | Wind | −⚡ at each Water station. Runners in a Pack are sheltered. |

| Weather | Protected by (equipped) |
|---|---|
| Sun | Glare Shades |
| Heat | Singlet, All-Weather Cap, Tech Shirt |
| Rain | All-Weather Cap, Weather Shell |
| Cold | Tech Shirt, Weather Shell |
| Wind | Weather Shell; or being in a Pack |

The Forecast cards are stored in `simulation/variants/forecast_cards.json`.

## Authority and vocabulary

The `RaceCards.docx` frozen table and [Race Card Simulation Effect Definitions](DRG-Race-Card-Simulation-Effect-Definitions.md) govern the 108 Race cards. The semantic definitions resolve ambiguous table rendering and earlier card rules. The current Course, Pack, Will, Pace, Finish, turn structure, and Gut Check rules below govern play, including the later designer consolidation. Earlier conflicting mechanics are [superseded](DRG-Superseded-Rules.md). **FROZEN** denotes a current playtest rule; **RULES REVIEW** is unresolved and is not silently made canonical.

Icons: Movement `→` (U+2192); Easy `▷`, Steady `▶`, Race `▶▶`, Push `▶▶▶`; Energy `⚡`. Movement and Pace symbols are distinct.

## Game and physical course

Race formats: marathon 26.2 miles; half marathon 13.1 miles. Supported base-game range: 4–12 runners, preferably 6–8; 12 is subject to physical/tabletop validation. No 13–20-runner deck expansion is planned. For a marathon, connect **13 physical 4 × 6-inch Course cards long-side to long-side** from the Start/Finish card. Each physical card covers **two total race miles**: one one-mile outbound lane along one side and one one-mile return lane along the opposite side, each divided into four quarter-mile arrows/spaces. Runners start at the Start/Finish end, travel away along one side, turn at the far end, and return along the opposite side to finish at Start/Finish. The 30-card inventory supplies 60 separately stored **one-mile side records**; a data side is not a whole physical card. The visible Course supports planning Pace, Training, Gear, treatment, station approach, slot retention, and sacrifice. The separate Finish extension supplies 0.2 or 0.1 mile. See [Course Rules](DRG-Course-Rules.md) for layout, boundaries and milestones. Race cards are 2.5 × 3.5-inch portrait cards.

## Simultaneous round — FROZEN

A round represents the **same race-time interval** for all runners; sequential resolution is administrative, not earlier race time. Track `round_start_position`, `current_resolution_position`, and `round_end_position`. Unless an explicit effect overrides it, same-round timing, eligibility, and Finish outcomes are simultaneous.

1. **Round Start:** activate staged Global effects; all runners select Pace simultaneously; from round 2 onward, form eligible Packs from the established Pace and Round Start positions; snapshot position, Pace, Pack, and other public simultaneous state. Pace locks for the round.
2. **Each runner, sequentially:** Replenish → Treat/Prepare → Movement → End.
3. **Round End:** record Pack cohesion without changing round membership; resolve simultaneous Finish places; expire Global/round effects; cleanup.

## Hand, draw, and card budget — FROZEN

Starting hand and maximum: **six** non-Condition cards; no minimum. At Replenish, draw **one** normal Race card if below six. A Condition is revealed and placed immediately, does not enter hand or consume the normal draw, and prompts replacement drawing until a normal card is drawn or the deck cannot supply one. No automatic refill to six, no retrieval from slots, and no fabricated card when draw and eligible discard are empty. If the draw pile is empty, shuffle eligible Race discard into it; exclude all hands, installed slots, Condition attachments, and staged cards. No generic End-turn Draw 1. Each runner has **one Treat/Prepare opportunity** and at most **two Race-card plays** per turn; normally at least one play is Movement. Installing/replacing Training or Gear, using Fuel Effect, or using a new hand card for Condition treatment/attachment spends **both** that Treat/Prepare opportunity and **one** of the two card plays, and contributes zero Movement Effort. Normally only one card play remains for Movement. Legal relocation of already-equipped Gear spends Treat/Prepare but no new card play; assistance likewise spends the requester's Treat/Prepare but no Race-card play. Direct Slot Movement spends one card play but no Treat/Prepare. Two Treat/Prepare and zero Movement, or zero cards, require an explicit override. No second Treat/Prepare action is allowed that turn. If no payable Movement/Effect card and no legal Treat/Prepare path exists after Will is unavailable, the simulator records the forced zero-card fallback; it creates no new gameplay action.

Relocating already-played Gear uses the one Treat/Prepare opportunity without using another Race-card play; it never grants a second Treat/Prepare action.

## Family use — FROZEN

Every non-Condition card is used in exactly one mode. **MOVEMENT:** use printed Effort, pay the printed Effort-band Movement Energy cost per card, and ignore its Effect. **EFFECT:** resolve the Effect, use no printed Effort, and pay no Movement-card Energy cost. Training/Gear/Fuel Effects resolve in Treat/Prepare; Event Effects resolve in Movement at their stated timing and still count as one of the two plays and the one-Event limit. Conditions print Severity, automatically enter play on draw, and cannot be played for Movement. Installed Training/Gear can be sacrificed directly from a normal slot for MOVEMENT after two complete runner turns of continuous installation (install on turn 10; eligible turn 12). Remove the card and end its Effect before Energy payment and Movement; printed Effort and normal Movement Energy cost apply, it occupies one of the two card plays, then it discards. Hand+hand, hand+slot, and slot+slot are legal within the two-card limit. Attached Condition-treatment cards are never eligible. Effort is never stored and Energy does not regenerate automatically.

The deck has 108 physical cards: 20 Training, 20 Gear, 22 Fuel, 30 Event, 16 Condition. Weather Shell takes the second Hydration Belt slot; Cold Snap replaces EV-010 Congestion; Cold Chills takes the second Dehydrated slot; Gashed Knee replaces Stomach Trouble. In the working candidate, Elastic Wrap replaces Recovery Sleeves (GE-017). See [Training](DRG-Training.md), [Gear](DRG-Gear.md), [Fuel](DRG-Fuel.md), [Events](DRG-Events.md), and [Conditions](DRG-Conditions.md).

## Pace, Energy, and Will — FROZEN

| Pace | Effort modifier | Base Pace Energy cost |
|---|---:|---:|
| Easy | +0 | 0 |
| Steady | +1 | 1 |
| Race | +2 | 1 |
| Push | +3 | 2 |

Starting and maximum Energy: **15**. Energy persists; Effort is immediate movement-performance input. No generic Energy-to-Movement conversion. Movement cards have the separate printed Energy cost listed below. Final Pace cost = base cost + mandatory additional costs − applicable preservation, floored at zero. Determine and pay the full legal turn cost before resolving Movement; event gains during/after Movement cannot finance it. Each runner starts with one Will, usable once per race. Calculate the otherwise-legal turn's total payable Pace and Movement-card Energy after Pack, Training, Gear, Condition, and other applicable cost reductions/preservation. Spend stored Energy first. If insufficient, Will covers the **exact remaining shortfall**, whether Pace, one or more Movement cards, or both; mark Will spent. Will does not add stored Energy or grant Effort, Movement, Difficulty relief, a higher legal Pace, Pack membership, or Condition treatment. At a Marathon Gut Check it may instead cover only the exact missing Energy when Prepared Effort already meets its requirement; it creates no stored Energy. Without Will, an unaffordable Pace steps down to a legal affordable Pace; an unaffordable Movement card remains illegal. Energy stays within 0–15 and a runner may finish at 0.

## Effort, Movement, and Course — FROZEN

| Printed Effort | Energy paid for MOVEMENT use |
|---:|---:|
| 1–3 | 0 |
| 4–6 | 1 ⚡ |
| 7+ | 2 ⚡⚡ |

Two Movement cards each pay their cost independently after Pace payment; EFFECT use pays no card Movement cost. A Movement card is payable if stored Energy plus an available Will can cover its cost after Pace and other legal reductions. Pace preservation applies to Pace cost, not a card’s printed Movement cost. Will pays only the resulting exact shortfall and does not replenish the track.


**1 Movement = 0.25 mile.** Direct +1/−1 Movement adds/removes one quarter-mile after converting Effort. Approximately 2 Effort per Movement is a **design-valuation heuristic only**, never a gameplay conversion. Sum printed Effort from the one or two Movement cards (Treat/Prepare contributes zero); apply Effort modifiers; add Pace modifier; subtract starting Course Difficulty once; apply Condition/Effort penalties; convert final integer result through Movement Model A; apply direct signed Movement; floor at zero; traverse Course and resolve boundaries/milestones. Positive direct Movement can make a base-zero result advance 0.25 mile. There is no two-mile turn ceiling. Porta-Potty Effect remains −1 direct Movement and +2 Energy after Movement.

| Calculated Effort result | Base miles |
|---|---:|
| ≤0 | 0 |
| 1–2 | 0.25 |
| 3–4 | 0.50 |
| 5–6 | 0.75 |
| 7–8 | 1.00 |
| 9–10 | 1.25 |
| 11–12 | 1.50 |
| 13–14 | 1.75 |
| 15–16 | 2.00 |
| 17–18 | 2.25 |
| 19–20 | 2.50 |
| 21–22 | 2.75 |
| 23–24 | 3.00 |
| Every additional two Effort | +0.25 |

At each one-mile boundary, stop, debit **2 integer Movement Result per completed quarter-mile**, and carry only positive remainder. Difficulty change = new Difficulty − previous Difficulty. Adjusted remainder = remainder − Difficulty change; do not charge full new Difficulty again. A nonpositive adjusted remainder stops at the boundary. Easier terrain does not create movement if there was no positive remainder on arrival. Repeat across multiple boundaries without resetting Effort. Direct Movement is applied separately after Base Movement and is not changed by boundary Difficulty accounting. The exact representation of direct Movement in the carried integer remainder is [RULES REVIEW](DRG-Rules-Review.md) where the two accounting methods would differ.

## Events and targeting — FROZEN

Events may be played only during Movement. Their MOVEMENT mode uses printed Effort and ignores Effect; their EFFECT mode resolves Effect and contributes no printed Effort. No more than one Event. Timing categories: `CURRENT_MOVEMENT`, `AFTER_MOVEMENT`, `NEXT_ROUND_STAGED`, `COURSE`, `GLOBAL`. Staged/Course/Global cards remain in their appropriate area until resolution/expiration, then discard. Targets include SELF, OTHER, COURSE, GLOBAL, and beneficial interaction. **OTHER Target Lock:** choose one eligible opponent; an opponent already targeted by a staged/active OTHER Event cannot receive a second OTHER Event until the first resolves/expires. SELF, COURSE, GLOBAL, and non-OTHER beneficial interactions do not acquire that lock merely by mentioning a runner. The full 30-slot current Event inventory is [here](DRG-Events.md).

## Conditions, Training, Gear, Fuel — FROZEN

Condition state has immutable Base Severity, permanently treated Current Severity, and Effective Severity after temporary suppression (minimum zero). All penalties/restrictions apply only when Effective Severity is positive. Hot Spot, Side Stitch, and Dead Legs subtract 1 direct Movement at Race/Push while active; Gashed Knee subtracts 1 direct Movement unconditionally; Sore Feet adds 2 Difficulty on Concrete/Asphalt while active. **Working candidate:** these direct Movement effects are replaced by −1 Movement Result for each untreated Condition, with a three-Condition limit; see [Working candidate rules](#working-candidate-rules) and [Conditions](DRG-Conditions.md). Named remedies set Current Severity to zero; Aid remedies Nausea/Gashed Knee and reduces Twisted Ankle Severity by 3 or Heat Exhaustion by 4. Nonpersistent Conditions at zero discard; persistent ones remain managed. Gear suppression changes only Effective Severity and rebounds when removed. Anti-Chafe prevents only a new Hot Spot. Compression Sleeves may be slotted, where they prevent a new Cramp or Tight Calf, or attached to a Tight Calf (Severity −2); they never attach to a Cramp.

Training has two slots. Persistent remains until replaced; Temporary(N) occupies a slot for N runner turns, with installation turn = Turn 1 and legal same-turn benefit. Replacing uses Treat/Prepare plus one new card play. Training never attaches. Gear has two normal Equipped slots, at most one Equipped Footwear, and compatible attachments outside normal slots, one job per physical card and normally one attached Gear per Condition. The machine-readable `is_footwear` flag enforces the sole footwear restriction: Road Trainers, Cushion Trainers, Trail Shoes, Tempo Trainers, and Carbon Racers count; Running Socks do not. Broad Gear categories are descriptive and create no other slot restrictions. An equipped Gear may be committed to compatible Condition treatment using Treat/Prepare, but an attached card cannot be moved, traded, slotted, played for Effort, or reassigned. When its Condition is completely removed, discard its attachments; mere partial reduction or persistent zero Severity does not release them. Replaced slotted cards discard and the new installation begins a fresh two-turn commitment. Temporary Gear counts installation turn as Turn 1; removed suppression rebounds. Fuel returns to eligible discard after Effect use and provides either +2 Energy or its printed remedy/Severity branch, never both. Nausea prints **“Cannot use Fuel”**: while active it prohibits Fuel **Effect** use, but a Fuel card may still be played for legal Movement with printed Effort and normal Movement Energy. Training Condition reductions occur once on installation to one eligible active Condition, and on later acquisition under the existing stacking rule. Hydration Belt gains +1 Energy at each applicable Water opportunity, not each runner-turn. Hot Spell and Cold Snap stage a one-round 1-Energy loss for the playing runner; matching equipped weather protection prevents that loss, and Pack preservation does not affect it. Helpful Runner gives another Runner +1 Energy without transferring the card. Detailed per-card entries are in the linked family files.

## Pack — FROZEN

No Pack forms in round 1, including at the shared starting position; Pack membership and preservation first become available at the start of round 2. From round 2 onward, after Pace selection, runners with the same Pace may form a Pack only within 0.5 mile of its leader, measured directly without chaining. If multiple legal Packs are available, choose the nearest leader; an exact distance tie uses stable leader runner ID. A Pack requires at least two runners; equal-position leaders are co-leaders. Membership is fixed for that round, with no separate mid-round voluntary exit; eligibility and membership are reevaluated at the next Round Start. Round End cohesion is observational. Pack preserves **1 Pace Energy**, stacking with Training/Gear preservation to a floor of zero. A runner may voluntarily stop at a legal quarter-mile position to preserve future cohesion; unused movement is lost. No timer, anchor, cooldown, size cap, or breakaway penalty. Zero-cost Steady/Race/Push and preservation stacking are **BALANCE WATCH**, not defects.

## Gut Checks and milestones — FROZEN

**Marathon implementation:** At miles 10, 18, and 23 pause traversal. Prepared Effort is printed Effort still in hand plus printed Effort in normal installed Training and Gear slots, plus applicable Strength Training +1, Mental Toughness +3, and Pace Band +2 bonuses. Played/sacrificed cards, discard, staged cards and Condition attachments do not count. Require both Prepared Effort and stored Energy; the one unspent Will may cover only the exact Energy shortfall when Effort passes. On passing, permanently clear that runner's checkpoint and continue remaining crossing Movement. On failing, stop exactly at the marker, lose remaining Movement, and enter Gut recovery without losing the former automatic 2 Energy. The arrival turn does not use a recovery turn. Mile 10 allows four subsequent recovery turns; mile 18 three; mile 23 two. Each recovery turn replenishes normally, permits one normal Treat/Prepare (including legal Fuel Energy Effects), and rechecks both requirements after relevant changes. After normal Replenish and Treat on the **first** recovery turn only, if still failing with a full six-card hand, optionally discard one chosen hand card and draw one normal replacement, resolving Conditions by the normal draw procedure; this special exchange uses no card play or Treat action and cannot repeat. Existing one-for-one assistance is an alternative use of the runner's available Treat/Prepare opportunity; it grants no helper debt. Passing permits normal Movement in that same recovery turn. Failing the last permitted recovery turn causes distinct `DNF — Failed Gut Check`; generic continuation DNF cannot preempt the window. Normal slotted cards never return to hand, and Direct Slot Movement is unavailable while the stall fails. The configurable simulation values **25/4, 30/2, 35/1** (Prepared Effort/Energy) are provisional test inputs, **not approved balance thresholds**.

**Half Marathon remains unchanged:** At miles 6 and 11 total printed Effort remaining in hand plus the existing active Gut bonuses. Thresholds remain 9 and 11; failure costs 2 Energy, and traversal resumes. The Marathon recovery architecture does not apply to the Half.

## Pre-race and Finish — FROZEN

Construct and reveal Course before trading. A one-for-one trade costs one move for each participant; giving and receiving are not charged separately. Each runner has three total moves/exchanges. A Deck Exchange costs one move. Acquired cards remain locked under the existing rule. The current three total pre-race exchanges remain; no reduction is part of v1.4.

Finish threshold is 26.2 or 13.1 miles; Course ends at 26.0 or 13.0. Finish has no Difficulty. A runner reaching exactly the Course endpoint with no positive legal Movement left has not finished. One positive legal quarter-mile Movement unit after the endpoint crosses the 0.2-mile Marathon or 0.1-mile Half Marathon extension, which has no Difficulty; stop immediately and lose unused movement. Finish the entire round before assigning simultaneous same-round placement: compare (1) sum of printed Effort in remaining hand after finishing turn, (2) remaining Energy, (3) unspent Will, then (4) share place. Movement-used cards are absent from hand; Conditions contribute no Effort. Seat order is not a tiebreak.

## Audit and playtest controls

Seed all Course selection/orientation, shuffles, draws, and deterministic policy tie-breaks; log hands privately for designer audit but never expose opponents' concealed cards or future draws to virtual runners. Record the Round Start snapshot, every Replenish/Condition chain, two-card budget, installed/attached states, selected Pace and cost/preservation/Will, plays and mandatory Event effects, target locks, movement conversion/direct modifiers/boundary remainder, milestones, Energy/waste, Pack cohesion, Finish comparison, and decision options/rationale. Track Event activation/play rate, direct Movement, Tough Decision replacements/Condition exposure, preservation stacking, and hand congestion. A competitive marathon around 25–35 rounds (center ~30), average ~0.85–1.0 miles per turn, and exceptional two-mile turns are **BALANCE WATCH targets**, not executable rules. No balance change follows from this documentation pass.

## Approved test-baseline preparation changes

Two active Training slots and two normal Equipped Gear slots apply. A third installation replaces one chosen card to eligible discard; compatible attached Gear occupies no normal Gear slot. Fuel Treat/Prepare recovery is +2 for every Fuel card. Electrolytes chooses exactly one of +2 Energy or Remedy Dehydrated; Salt Tabs chooses exactly one of +2 Energy or Remedy Cramp. Energy is legal without the named Condition; remedy is legal only while that Condition is active. Banana and Water Bottle choose +2 Energy or Severity −2 to their named Condition. Installed Training resistance reduces starting Current Severity when a matching Condition is acquired; installation also reduces one eligible active Condition once. Distinct acquisition reductions stack and floor at zero. See the family inventories.

## AI Victory Directive — approved simulator policy

The virtual runner's primary objective is to finish ahead of all opponents in the fewest practical turns. Legal Pace and complete-turn plans are compared by expected forward progress, estimated remaining turns, competitive position, and sustainable Energy. Training, Gear, Fuel, Condition relief, Packs, and card retention serve that objective. Resource efficiency alone does not justify delaying progress. Will is a payment resource for the fastest sustainable finishing line, not a reserve to protect for its own sake; it may be exhausted at the Finish. Setup/replacement considers immediate Movement opportunity cost, the displaced installed card, and a remaining-distance-discounted future benefit. A zero-Movement plan is strongly disfavored when legal forward progress is available, except for material survival or severe Condition relief. Profile style has secondary precedence and cannot override the Victory Directive. See [Simulation Decision Rules](simulation/Simulation-Decision-Rules.md) for deterministic AI scoring and information limits. The scorer uses the frozen printed Movement Energy costs and compares effect-mode plans against paid Movement alternatives.

## Stations, assistance, and DNF — FROZEN v1.3

At each Water or Aid milestone, resolve **every** active Condition listing that station as an allowed remedy or Severity reduction. Water sets Dehydrated Current Severity to zero. Aid sets Nausea and Gashed Knee to zero, reduces Twisted Ankle by 3, and reduces Heat Exhaustion by 4, flooring at zero. In the working candidate, Aid also sets Cold Chills to zero. Remove nonpersistent Conditions at zero; persistent Conditions retain their state. Resolve any station Energy gain independently.

A stranded runner may request a one-for-one assistance card swap during their final available Treat/Prepare opportunity. The requester chooses **any eligible active runner** as partner. The swap consumes the requester's one Treat/Prepare action, uses no Race-card play slot, and gives the helper no out-of-turn action cost or future debt; the helper gives up the exchanged card. The received card enters hand immediately and follows normal legality. It may be played this turn within the remaining two-card limit if legal, but no second Treat/Prepare action is granted. A card needing Treat/Prepare can establish a next-turn recovery path. Nausea still forbids Fuel Effect use.

Outside a Marathon Gut stall, a runner is DNF only after stored Energy is zero, Will is spent, no meaningful legal hand or eligible slot Movement, self-recovery/replenishment/station route remains, and the final assistance opportunity yields no viable swap. A Marathon runner still failing after the final 4/3/2 Gut recovery turn instead receives the separate `failed_gut_check` DNF reason. DNF is distinct from Finish, retains distance and state, has no finishing place, and ends that runner's active turns. The race continues until all runners have finished or are DNF.
