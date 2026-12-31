# DRG Simulation Foundation

Deterministic, audit-first baseline for Downtown Running Game. Markdown is the human-readable specification; JSON companions are validated engine inputs.

## Play

- [Rulebook](DRG-Rulebook.md) ([printable PDF](DRG-Rulebook.pdf)): the current rules. The game ends when someone wins.
- [Quick Reference](DRG-Quick-Reference.pdf): one page to print for the table.
- [Race Card List](DRG-Race-Card-List.pdf): all 108 Race Cards by family, with numbers, Effort, bolts and Effects.
- [Print-and-Cut Race Cards](DRG-Print-and-Cut-Race-Cards.pdf): all 108 Race Cards in black and white, nine to a page. Print at 100% and cut along the dashed lines.
- [Other Card List](DRG-Other-Card-List.pdf): the information for the Pace, Forecast, Course and Start/Finish cards, the markers and eight marathon courses.
- [Pace Card](DRG-Print-and-Cut-Pace-Card.pdf): one shared 6 x 4 inch card with a row for each Pace.
- [Playtest Checklist](DRG-Playtest-Checklist.pdf): observer pages 1–4 (one set per game) and the player feedback form, pages 5–6 (one per player).
- [Draft Card Set](DRG-Draft-Card-Set.md): the current Training, Gear, Fuel and Event cards.

The sections below describe the simulator and earlier versions.

## Run

```bash
python3 engine/simulate.py --config simulation/config.json --output output
python3 -m unittest discover -s tests -v
```

The supplied simulation configuration is historical. Do not run a formal marathon as part of the frozen redesign validation.

## Movement implementation status

**Frozen card redesign under validation.** The live race path now executes Replenish, Treat/Prepare, combined Pace/Movement payment and Will, Pack preservation, installed Training/Gear, Fuel/remedies, Condition treatment/suppression, mandatory Event timing, Gut Checks, Effective Difficulty boundaries, Finish extension, and same-round placement. Validation uses bounded turn/round fixtures; it does not run the 8-runner marathon.

## Working candidate

`simulation/config-working-candidate.json` is the current design candidate. Its Condition rules are documented in [Conditions](DRG-Conditions.md): at most three active Conditions (the lowest Severity is discarded), −1 Movement Result for each untreated Condition, and revised Condition cards. Its card file is `simulation/variants/race_cards-conditions-proposed.json`; the Gear, Fuel, Training and combined card lists show that text, while `data/race_cards.json` and `data/Race-Cards.md` keep the printed baseline. All of its rule changes (18 starting Energy, Race Day Forecast, Pace values, Movement, Difficulty and Conditions) are written up in the rulebook's [Working candidate rules](DRG-Canonical-Playtest-Rules.md#working-candidate-rules) section.

## Frozen 108-card redesign

Current source: `DRG-Canonical-Playtest-Rules.md`, `DRG-Race-Card-Simulation-Effect-Definitions.md`, and `data/race_cards.json`. Non-Condition cards use either MOVEMENT (Effort plus 0/1/2 Energy by Effort band) or EFFECT (no printed Effort or card Movement cost). Conditions have Severity. The Pace costs and starting Energy remain unchanged.

## v1.3 cleanup

Water and Aid treat every eligible active Condition. In-race assistance is a one-for-one swap using the requester's Treat/Prepare action. The physical requester chooses any eligible active helper; the deterministic simulation selects the race leader or second place when the requester leads. Exhausted runners may be DNF without receiving a finishing place. See the canonical rules and simulation documents for action timing and audit events.

## v1.4 candidate for review

The uncommitted v1.4 candidate uses a six-card opening hand and up to two normal draws without exceeding the hand maximum, allows eligible installed Training/Gear to move directly after two complete runner turns, and commits Condition attachments until complete Condition removal. See [Executive Gameplay Summary](DRG-v1.4-Executive-Gameplay-Summary.md) and [Gameplay Validation Checklist](DRG-v1.4-Gameplay-Validation-Checklist.md). No multi-seed balance study has been run for this candidate.

The physical marathon connects 13 two-mile Course cards long-side to long-side, with Start/Finish at one end. Each card has a one-mile outbound lane and a one-mile return lane in four quarter-mile spaces; structured data stores the 60 lanes separately. A new hand card installed or used for treatment consumes one Treat/Prepare and one of two card plays. Broad Gear categories are descriptive; only `is_footwear` limits equipment to one shoe card. Nausea's printed `Cannot use Fuel` blocks Fuel Effects but leaves legal Fuel Movement available.
