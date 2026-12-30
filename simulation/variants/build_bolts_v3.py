"""Build the third-pass card sets from race_cards-bolts-v2.json (playtest drafts), one change per file:

race_cards-v3-longrun2.json     Long Run: 2 bolts
race_cards-v3-cheap-gear.json   narrow prevention Gear: 1 bolt
race_cards-v3-effort6.json      narrow prevention Gear: Effort 6, still 2 bolts
race_cards-v3-combined.json     Long Run 2 bolts and narrow prevention Gear Effort 6 (ADOPTED)

The adopted set is also written as race_cards-draft.json, the current draft card set, with its review
table in DRG-Draft-Card-Set.md.
Run from the repo root: python simulation/variants/build_bolts_v3.py
"""
import copy
import json
from pathlib import Path

from build_bolts_v2 import BOLTS as V2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LONG_RUN = ['TR-001', 'TR-002']
NARROW = ['GE-003', 'GE-006', 'GE-008', 'GE-014', 'GE-015']  # Socks, Cap, Tech Shirt, Anti-Chafe, Singlet
VARIANTS = {'longrun2': [(LONG_RUN, 'bolts', 2)], 'cheap-gear': [(NARROW, 'bolts', 1)],
            'effort6': [(NARROW, 'effort', 6)],
            'combined': [(LONG_RUN, 'bolts', 2), (NARROW, 'effort', 6)]}
ADOPTED = 'combined'
# Attack Events, adopted December 29, 2026 (tested in tools/attack_test.py): low Effort, no bolts, stronger Effect.
# id: (Effort, spaces the target loses, card text)
ATTACKS = {'EV-001': (2, 3, 'Runner -→→→'), 'EV-002': (3, 3, 'Runner -→→→'),
           'EV-011': (2, 3, 'Runner -→→→ or -⚡⚡'), 'EV-012': (3, 3, 'Runner -→→→ or -⚡⚡'),
           'EV-025': (3, 3, 'Runner -→→→ or -⚡⚡'), 'EV-030': (3, 2, 'Runner -→→; No Pack (1 Round)')}
# Terrain cards, adopted December 29, 2026 (tested in tools/card_setup_test.py).
# id: (bolts, card text, replacement for the first effect component, reason); None keeps what is there.
TRAIL = {'type': 'energy_gain', 'route': 'Trail', 'or_elevation': ['Rolling'], 'energy_delta': 1}
TERRAIN = {
    **dict.fromkeys(('TR-015', 'TR-016'), (2, 'Trail/Rolling: +⚡', TRAIL, 'Moderate: Trail and Rolling miles')),
    'GE-005': (2, 'Trail/Rolling: +⚡; Prevent Twisted Ankle', TRAIL,
               'Moderate: Trail and Rolling Energy, prevents Twisted Ankle; 2 bolts make it worth slotting'),
    **dict.fromkeys(('GE-001', 'GE-002'), (2, None, None, 'Moderate: Energy on Asphalt; 2 bolts make it worth slotting')),
    'GE-020': (2, None, None, 'Moderate: Concrete Energy, prevents and treats Sore Feet; 2 bolts make it worth slotting'),
    'CO-009': (None, 'Concrete: +2', {'type': 'difficulty_delta', 'surface': ['Concrete'], 'difficulty_delta': 2}, None),
    'CO-013': (None, 'Trail/Descent: +2', {'type': 'difficulty_delta', 'route': ['Trail'],
                                           'or_elevation': ['Descent', 'Steep Descent'], 'difficulty_delta': 2}, None)}
REASONS = {**{cid: reason for cid, (_, reason) in V2.items()},
           **{cid: 'Attack: weak to run with, strong against a rival' for cid in ATTACKS},
           **{cid: change[3] for cid, change in TERRAIN.items()},
           **{cid: 'Broad, but Effort 7 needs 2 bolts to be worth slotting' for cid in LONG_RUN}}



def strengthen_attacks(cards):
    for card in cards:
        if card['id'] in ATTACKS:
            effort, spaces, text = ATTACKS[card['id']]
            card.update(effort=effort, bolts=0, movement_energy_cost=0, movement_energy_icon='', effect_text=text)
            for part in card['effect_components']:
                if part['type'] == 'direct_movement':
                    part['value'] = -spaces
                elif part['type'] == 'energy_delta':
                    part['value'] = -2



def adopt_terrain(cards):
    for card in cards:
        if card['id'] in TERRAIN:
            bolts, text, effect, _ = TERRAIN[card['id']]
            if bolts is not None:
                card.update(bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts)
            if text:
                card['effect_text'], card['effect_components'][0] = text, dict(effect)


# Events always give Effort and Effect. These hit the whole table, or move another runner, next round.
EVENT_TEXT = {'EV-006': ('Everyone -⚡ next round', {'everyone': True}), 'EV-010': ('Everyone -⚡ next round', {'everyone': True}),
              'EV-009': ('Everyone -→ next round', {'everyone': True}), 'EV-020': ('Runner +→ next round', {'runner_moves': 1})}


def update_events(cards):
    for card in cards:
        if card['id'] in EVENT_TEXT:
            text, fields = EVENT_TEXT[card['id']]
            card.update(effect_text=text, **fields)


if __name__ == '__main__':
    base = json.loads((HERE / 'race_cards-bolts-v2.json').read_text(encoding='utf-8'))
    for name, changes in VARIANTS.items():
        cards = copy.deepcopy(base)
        for ids, field, value in changes:
            for card in cards:
                if card['id'] in ids:
                    card[field] = value
                    card['movement_energy_cost'] = card['bolts']
                    card['movement_energy_icon'] = '⚡' * card['bolts']
        (HERE / f'race_cards-v3-{name}.json').write_text(
            json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(name)
        if name == ADOPTED:
            strengthen_attacks(cards)
            adopt_terrain(cards)
            update_events(cards)
            (HERE / 'race_cards-draft.json').write_text(
                json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            before = {card['id']: card for card in base}
            rows, totals = [], {}
            for card in cards:
                if card['family'] == 'Condition':
                    continue
                old = before[card['id']]
                changed = (old['effort'], old['bolts']) != (card['effort'], card['bolts'])
                total = totals.setdefault(card['family'], [0, 0])
                total[0] += card['effort']
                total[1] += card['bolts']
                rows.append(f"| {card['id']} | {card['title']} | {card['effort']} | {'⚡' * card['bolts'] or '—'} | "
                            f"{card['effect_text']} | {REASONS[card['id']]}{' (changed in third pass)' if changed and card['id'] not in {**ATTACKS, **TERRAIN} else ''} |")
            summary = ', '.join(f'{family} {effort} Effort / {bolts} bolts' for family, (effort, bolts) in totals.items())
            (ROOT / 'DRG-Draft-Card-Set.md').write_text('\n'.join([
                '# Draft card set', '',
                'Current draft for the original equation: Movement = Effort + Pace - Difficulty - Severity. Bolts are paid '
                'when a card is played for Effort. An Event always gives its Effort and its Effect. A slotted Training or Gear card preserves its bolts of your spending '
                'each turn.', '', f'Totals: {summary}. Generated by simulation/variants/build_bolts_v3.py.', '',
                '| Card | Title | Effort | Bolts | Effect | Reason |', '| --- | --- | --- | --- | --- | --- |',
                *rows, '']), encoding='utf-8')
            print(summary)
