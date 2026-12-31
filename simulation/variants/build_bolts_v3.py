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
import re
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


# Adopted December 30, 2026 (tested in tools/event_test.py): 13 good, 13 bad and 4 rival Events.
# Good Events have low Effort, bad ones high Effort, and a rival card also costs the runner who plays it.
WILD_BOLTS = {'good': 0, 'rival': 0, 'bad': 1}  # and 1 more above Effort 6
WILD_REASONS = {'good': 'Good: helps you, so its Effort is low', 'bad': 'Bad: hurts, so its Effort is high',
                'rival': 'Rival: hits another runner and costs you too'}


def adopt_wild_events(cards):
    source = json.loads((HERE / 'race_cards-events-balanced.json').read_text(encoding='utf-8'))
    balanced = {c.get('replaces', c['id']): c for c in source if c['family'] == 'Event'}
    # Helpful Runner stays, so Dropped Gel takes the second Tailwind's place instead.
    balanced['EV-004'] = {**balanced['EV-020'], 'replaces': 'EV-004'}
    balanced['EV-020'] = {'effort': 3, 'event_balance': 'good'}
    for i, card in enumerate(cards):
        if card['family'] != 'Event':
            continue
        new = balanced[card['id']]
        if new.get('replaces'):
            card = cards[i] = copy.deepcopy(new)
        kind = new['event_balance']
        bolts = WILD_BOLTS[kind] + (new['effort'] > 6)
        card.update(effort=new['effort'], event_balance=kind, bolts=bolts, movement_energy_cost=bolts,
                    movement_energy_icon='⚡' * bolts)
        if kind == 'rival':
            card['self_cost'] = new['self_cost']


# Rarely slotted cards, adopted December 30, 2026 (tested in tools/slot_card_test.py).
# title: (Effort, bolts, effects to add or None, reason)
SLOT_CARDS = {
    'Weather Shell': (6, 2, None, 'Rain, Wind and Chills; 2 bolts make it worth slotting'),
    'Compression Sleeves': (5, 2, None, 'Prevents two Conditions; 2 bolts make it worth slotting'),
    'Elastic Wrap': (5, 2, None, 'Prevents two Conditions; 2 bolts make it worth slotting'),
    'Downhill Practice': (4, 2, [{'type': 'energy_gain', 'elevation': ['Descent', 'Steep Descent'], 'energy_delta': 1}],
                          'Easier Descents and Energy on them'),
    'Intervals': (6, 2, None, 'Best slot for runners who Push')}


def adopt_slot_cards(cards):
    for card in cards:
        if card['title'] in SLOT_CARDS:
            effort, bolts, extra, _ = SLOT_CARDS[card['title']]
            card.update(effort=effort, bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts)
            card['effect_components'] += extra or []
            if card['title'] == 'Intervals':
                card['effect_components'][0]['energy_delta'] = 2
            if card['title'] == 'Weather Shell':  # Cold left the card on December 31, 2026, to fit five words
                card['effect_components'][0]['weather'] = ['Rain', 'Wind']


# Card text in the wording standard (DRG-Card-Wording.md): five words at most, not counting numbers and symbols.
# Adopted December 31, 2026. Other cards already followed it.
WORDING = {
    'Long Run': '▶▶: Keep ⚡; Prevent Nausea; Dead Legs -2', 'Base Miles': '▶: +⚡; Dead Legs/Tight Calf -1',
    'Hill Repeats': 'Incline: Difficulty -2; Steep Incline: Difficulty -1', 'Intervals': '▶▶▶: +⚡⚡',
    'Downhill Practice': 'Descent: Difficulty -2, +⚡; Steep Descent: Difficulty -1, +⚡',
    'Strength Training': 'Gut Check: +1; Cramp/Tight Calf -1', 'Pace Practice': '▶: Keep ⚡; Side Stitch: Prevent, -2',
    'Form Drills': 'Flat: +⚡; Hot Spot/Sore Feet -1', 'Mental Toughness': 'Gut Check: +3',
    'Pace Band': 'Gut Check: +2', 'Running Socks': 'Blister: Prevent/-2',
    'All-Weather Cap': 'Heat/Rain: Keep ⚡; Prevent Overheated', 'Tech Shirt': 'Heat/Cold: Keep ⚡; Prevent Chills',
    'Glare Shades': 'Sun: Keep ⚡; Prevent Gashed Knee', 'Singlet': 'Heat: Keep ⚡; Prevent Overheated',
    'Weather Shell': 'Rain/Wind: Keep ⚡; Chills: Prevent/-2', 'Tempo Trainers': '▶/▶▶: +⚡ (5 turns)',
    'Carbon Racers': '▶▶/▶▶▶: +⚡⚡ (3 turns)', 'Pace Watch': '+⚡ (2 turns)',
    'Hydration Belt': 'Water: +⚡; Prevent Dehydrated', 'Anti-Chafe': 'Hot Spot: Prevent/-2',
    'Elastic Wrap': 'Twisted Ankle/Gashed Knee: Prevent/-2',
    'Compression Sleeves': 'Prevent Cramp; Tight Calf: Prevent/-2',
    'Support Insoles': 'Concrete: +⚡; Sore Feet: Prevent/-2', 'Energy Chews': '+⚡⚡ or Dead Legs -2',
    'Banana': '+⚡⚡ or Tight Calf -2', 'Water Bottle': '+⚡⚡ or Overheated -2',
    'Sports Drink': '+⚡⚡ or Remedy Side Stitch', 'Electrolytes': '+⚡⚡ or Remedy Dehydrated',
    'Salt Tabs': '+⚡⚡ or Remedy Cramp', 'Orange Slice': '+⚡⚡ or Remedy Nausea', 'Headwind': '-⚡; Runner: -→→→',
    'Potholes': '-⚡; Runner: -⚡⚡ or -→→→', 'Wild Goose Chase': '-→; Runner: -⚡⚡ or -→→→',
    'Untied Lace': '-→; Runner: -→→, No Pack', 'Sudden Rain': 'Next mile: Difficulty +1 (4 rounds)',
    'Hot Spell': 'Heat: Everyone -⚡', 'Cold Snap': 'Cold: Everyone -⚡', 'Congestion': 'Everyone -→',
    'Friendly Rival': '+→; Runner: +→', 'Helpful Runner': 'Runner: +→', 'Perfect Rhythm': '+→→',
    'Crosswind': 'Everyone on your mile -⚡', 'Uneven Pavement': '-→ or -⚡', 'Distracting Sign': '-→ or -⚡',
    'Hot Spot': '', 'Sore Feet': 'Concrete: Difficulty +2', 'Nausea': 'Fuel Effects: Remedy Nausea only',
    'Gashed Knee': 'Trail/Descent: Difficulty +2', 'Twisted Ankle': 'No ▶▶/▶▶▶', 'Heat Exhaustion': 'No ▶▶/▶▶▶',
    'Crowd Support': '+⚡; Runner: +⚡', 'High Five': '+⚡; Runner: +⚡', 'Dehydrated': 'Any Pace: -⚡'}
# Shorter names printed on two Conditions. The simulator still knows them by their full titles.
PRINTED_TITLE = {'Cold Chills': 'Chills', 'Heat Exhaustion': 'Overheated'}
WORD = re.compile("[A-Za-z][A-Za-z'-]*")


def reword(cards):
    assert WORDING.keys() <= {card['title'] for card in cards}
    for card in cards:
        card['effect_text'] = WORDING.get(card['title'], card['effect_text'])
        assert len(WORD.findall(card['effect_text'])) <= 5, (card['title'], card['effect_text'])
        card['printed_title'] = PRINTED_TITLE.get(card['title'], card['title'])
        # Printed number. The new Events keep their own engine ids but print the number of the card they replaced.
        card['card_number'] = card.get('replaces', card['id'])


def reason(card):
    if card['family'] == 'Event':
        return WILD_REASONS[card['event_balance']]
    return SLOT_CARDS[card['title']][-1] if card['title'] in SLOT_CARDS else REASONS[card['id']]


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
            # The set as it stood on December 29, 2026; tools/event_test.py and tools/slot_card_test.py compare with it.
            (HERE / 'race_cards-draft-dec29.json').write_text(
                json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            adopt_wild_events(cards)
            adopt_slot_cards(cards)
            reword(cards)
            (HERE / 'race_cards-draft.json').write_text(
                json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            rows, totals = [], {}
            for card in cards:
                if card['family'] == 'Condition':
                    continue
                total = totals.setdefault(card['family'], [0, 0])
                total[0] += card['effort']
                total[1] += card['bolts']
                rows.append(f"| {card['card_number']} | {card['printed_title']} | {card['effort']} | {'⚡' * card['bolts'] or '—'} | "
                            f"{card['effect_text']} | {reason(card)} |")
            summary = ', '.join(f'{family} {effort} Effort / {bolts} bolts' for family, (effort, bolts) in totals.items())
            (ROOT / 'DRG-Draft-Card-Set.md').write_text('\n'.join([
                '# Draft card set', '',
                'Current draft for the original equation: Movement = Effort + Pace - Difficulty - Severity. Bolts are paid '
                'when a card is played for Effort. An Event always gives its Effort and its Effect. A slotted Training or Gear card preserves its bolts of your spending '
                'each turn.', '', f'Totals: {summary}. Generated by simulation/variants/build_bolts_v3.py.', '',
                '| Card | Title | Effort | Bolts | Effect | Reason |', '| --- | --- | --- | --- | --- | --- |',
                *rows, '']), encoding='utf-8')
            print(summary)
