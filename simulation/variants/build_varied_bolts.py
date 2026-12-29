"""Build race_cards-varied-bolts.json: bolts (Energy) set per card, no longer tied to Effort (playtest draft).

Training and Gear: bolts balance the Effect (Broad 0, Moderate 1, Narrow 2). Fuel and Events: by theme.

Bolts are what a card costs when played for Effort and, under slot_preserve_energy, what a slotted
Training or Gear card preserves of the runner's spending each turn. Each family's bolt total matches
the old Effort-tied total (Training 29, Gear 26, Fuel 23, Event 35). Scale 0-3.
Writes the card file and DRG-Varied-Bolts-Draft.md (review table).
Run from the repo root: python simulation/variants/build_varied_bolts.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# card id: (bolts, reason)
BOLTS = {
    'TR-001': (0, 'Broad: Cheaper Race, prevents Nausea and treats Dead Legs'),
    'TR-002': (0, 'Broad: Cheaper Race, prevents Nausea and treats Dead Legs'),
    'TR-003': (0, 'Broad: Energy on every Steady turn, plus treatment'),
    'TR-004': (2, 'Narrow: Energy only at Race'),
    'TR-005': (1, 'Moderate: Energy on Steady turns'),
    'TR-006': (1, 'Moderate: Energy on Steady turns'),
    'TR-007': (1, 'Moderate: Energy on Push turns'),
    'TR-008': (1, 'Moderate: Energy on Push turns'),
    'TR-009': (2, 'Narrow: Climbs only'),
    'TR-010': (2, 'Narrow: Climbs only'),
    'TR-011': (2, 'Narrow: Gut Checks and two Conditions'),
    'TR-012': (2, 'Narrow: Gut Checks and two Conditions'),
    'TR-013': (2, 'Narrow: Side Stitch only; Steady is already free'),
    'TR-014': (2, 'Narrow: Side Stitch only; Steady is already free'),
    'TR-015': (2, 'Narrow: Trail only'),
    'TR-016': (2, 'Narrow: Trail only'),
    'TR-017': (1, 'Moderate: Flat Energy plus two Conditions'),
    'TR-018': (2, 'Narrow: Descents only'),
    'TR-019': (2, 'Narrow: Gut Checks only'),
    'TR-020': (2, 'Narrow: Gut Checks only'),
    'GE-001': (1, 'Moderate: Energy on Asphalt'),
    'GE-002': (1, 'Moderate: Energy on Asphalt'),
    'GE-003': (2, 'Narrow: Blister only'),
    'GE-004': (0, 'Broad: Energy on every Steady turn, prevents Dead Legs'),
    'GE-005': (1, 'Moderate: Big Trail Energy, prevents Twisted Ankle'),
    'GE-006': (2, 'Narrow: Heat and Rain, one Condition'),
    'GE-007': (1, 'Moderate: Energy at Steady or Race, 5 rounds'),
    'GE-008': (2, 'Narrow: Cold and Heat, one Condition'),
    'GE-009': (1, 'Moderate: Energy on Steady turns'),
    'GE-010': (2, 'Narrow: Sun, one Condition'),
    'GE-011': (1, 'Moderate: Big Race/Push Energy, 3 rounds'),
    'GE-012': (0, 'Broad: Energy at every Water, prevents Dehydrated'),
    'GE-013': (0, 'Broad: Three weathers, prevents and treats Cold Chills'),
    'GE-014': (2, 'Narrow: Hot Spot only'),
    'GE-015': (2, 'Narrow: Heat, one Condition'),
    'GE-016': (2, 'Narrow: Energy for 2 rounds only'),
    'GE-017': (2, 'Narrow: Treats two Conditions; nothing while slotted'),
    'GE-018': (2, 'Narrow: Gut Checks only'),
    'GE-019': (1, 'Moderate: Prevents two Conditions, treats one'),
    'GE-020': (1, 'Moderate: Concrete Energy, prevents and treats Sore Feet'),
    'FU-001': (1, 'Gel: light'),
    'FU-002': (0, 'Gel: light'),
    'FU-003': (1, 'Gel: light'),
    'FU-004': (1, 'Chews: a little to carry'),
    'FU-005': (2, 'Chews: a little to carry'),
    'FU-006': (1, 'Banana: some weight'),
    'FU-007': (2, 'Banana: some weight'),
    'FU-008': (2, 'Snack bar: heavy to run on'),
    'FU-009': (3, 'Snack bar: heavy to run on'),
    'FU-010': (0, 'Water: easy'),
    'FU-011': (1, 'Water: easy'),
    'FU-012': (0, 'Water: easy'),
    'FU-013': (0, 'Drink: easy'),
    'FU-014': (1, 'Drink: easy'),
    'FU-015': (1, 'Drink: easy'),
    'FU-016': (0, 'Electrolytes: light'),
    'FU-017': (1, 'Electrolytes: light'),
    'FU-018': (1, 'Electrolytes: light'),
    'FU-019': (0, 'Salt tabs: tiny'),
    'FU-020': (1, 'Salt tabs: tiny'),
    'FU-021': (1, 'Orange slice: some weight'),
    'FU-022': (3, 'Gummy bears: a sugar crash'),
    'EV-001': (2, 'Running into wind costs'),
    'EV-002': (3, 'Running into wind costs'),
    'EV-003': (0, 'Wind at your back'),
    'EV-004': (1, 'Wind at your back'),
    'EV-005': (1, 'Wet roads cost a little'),
    'EV-006': (2, 'Heat costs'),
    'EV-007': (0, 'Cool air is free'),
    'EV-008': (1, 'Sun lifts you a little'),
    'EV-009': (1, 'Weaving through a crowd'),
    'EV-010': (2, 'Cold costs'),
    'EV-011': (1, 'Dodging holes'),
    'EV-012': (2, 'Dodging holes'),
    'EV-013': (2, 'An open road invites a surge'),
    'EV-014': (0, 'The best line is free'),
    'EV-015': (0, 'The crowd carries you'),
    'EV-016': (1, 'The crowd carries you'),
    'EV-017': (2, 'Hard choices are draining'),
    'EV-018': (0, 'A high five is free'),
    'EV-019': (1, 'Racing a rival costs a little'),
    'EV-020': (1, 'Helping costs a little'),
    'EV-021': (1, 'Second wind: cheap to run on'),
    'EV-022': (2, 'Second wind: cheap to run on'),
    'EV-023': (3, 'Perfect rhythm, at full effort'),
    'EV-024': (0, 'Feeling good is free'),
    'EV-025': (3, 'A wild chase is exhausting'),
    'EV-026': (1, 'A stop and restart'),
    'EV-027': (1, 'Keeping up with a dog'),
    'EV-028': (0, 'A laugh is free'),
    'EV-029': (0, 'A donut is free'),
    'EV-030': (1, 'Stopping to retie'),
}

if __name__ == '__main__':
    from engine.simulate import movement_energy_cost
    subprocess.run([sys.executable, str(ROOT / 'simulation/variants/build_severity_scaled.py')],
                   check=True, capture_output=True)
    cards = json.loads((ROOT / 'simulation/variants/race_cards-severity-scaled.json').read_text(encoding='utf-8'))
    rows, totals = [], {}
    for card in cards:
        if card['family'] == 'Condition':
            continue
        old = movement_energy_cost(card)
        bolts, reason = BOLTS[card['id']]
        card['bolts'] = bolts
        card['movement_energy_cost'] = bolts
        card['movement_energy_icon'] = '⚡' * bolts
        fam = totals.setdefault(card['family'], [0, 0])
        fam[0] += old
        fam[1] += bolts
        rows.append(f"| {card['id']} | {card['title']} | {card['effort']} | {'⚡' * old or '—'} | "
                    f"**{'⚡' * bolts or '—'}** | {reason} |")
    assert all(old == new for old, new in totals.values()), totals
    out = ROOT / 'simulation/variants/race_cards-varied-bolts.json'
    out.write_text(json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    doc = ['# Varied bolts draft', '',
           'Bolts (Energy) set per card instead of by Effort. Bolts are paid when a card is played for '
           'Effort; a slotted Training or Gear card preserves its bolts of your spending each turn. '
           'Each family keeps its old bolt total. Generated by simulation/variants/build_varied_bolts.py.', '',
           '| Card | Title | Effort | Old bolts | New bolts | Reason |', '| --- | --- | --- | --- | --- | --- |',
           *rows, '']
    (ROOT / 'DRG-Varied-Bolts-Draft.md').write_text('\n'.join(doc), encoding='utf-8')
    print(out.name, totals)
