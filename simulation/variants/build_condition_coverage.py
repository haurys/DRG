"""Build race_cards-coverage.json: every Condition gets a preventing card and a treatment (playtest draft).

Rule being tested: each Condition has a card that prevents it (slotted Gear or installed
Training) and a Fuel or Gear card that treats or remedies it if it is not prevented.
Includes the weather Gear preventions from build_weather_gear.py. Same 108 cards; only
existing cards gain an extra job, and Recovery Sleeves
becomes Elastic Wrap (Twisted Ankle or Gashed Knee: -2). Cold Chills also gets Aid relief via the config option
aid_remedies_add: ["Cold Chills"].
Run from the repo root: python simulation/variants/build_condition_coverage.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cards = json.loads((ROOT / 'data/race_cards.json').read_text(encoding='utf-8'))

# title -> (new effect text, components to add). Text replaces the printed effect text.
CHANGES = {
    # Gear: prevention when slotted; some also attach to treat.
    'Running Socks': ('Slotted: Prevent Blister; Blister: -2',
                      [{'type': 'condition_prevention', 'condition': 'Blister'}]),
    'Anti-Chafe': ('Slotted: Prevent Hot Spot; Hot Spot: -2',
                   [{'type': 'condition_suppression', 'condition': 'Hot Spot', 'severity_delta': -2}]),
    'Cushion Trainers': ('▶: +⚡; Prevent Dead Legs',
                         [{'type': 'condition_prevention', 'condition': 'Dead Legs'}]),
    'Support Insoles': ('Concrete: +⚡; Slotted: Prevent Sore Feet; Sore Feet: -2',
                        [{'type': 'condition_prevention', 'condition': 'Sore Feet'},
                         {'type': 'condition_suppression', 'condition': 'Sore Feet', 'severity_delta': -2}]),
    'Hydration Belt': ('+⚡ at Water; Prevent Dehydrated',
                       [{'type': 'condition_prevention', 'condition': 'Dehydrated'}]),
    'Trail Shoes': ('Trail: +⚡⚡; Prevent Twisted Ankle',
                    [{'type': 'condition_prevention', 'condition': 'Twisted Ankle'}]),
    'Glare Shades': ('No -⚡ Sun; Prevent Gashed Knee',
                     [{'type': 'condition_prevention', 'condition': 'Gashed Knee'}]),
    'Singlet': ('No -⚡ Heat; Prevent Heat Exhaustion',
                [{'type': 'condition_prevention', 'condition': 'Heat Exhaustion'}]),
    'All-Weather Cap': ('No -⚡ Heat/Rain; Prevent Heat Exhaustion',
                        [{'type': 'condition_prevention', 'condition': 'Heat Exhaustion'}]),
    'Tech Shirt': ('No -⚡ Cold/Heat; Prevent Cold Chills',
                   [{'type': 'condition_prevention', 'condition': 'Cold Chills'}]),
    'Weather Shell': ('No -⚡ Cold/Rain/Wind; Slotted: Prevent Cold Chills; Cold Chills: -2',
                      [{'type': 'condition_prevention', 'condition': 'Cold Chills'},
                       {'type': 'condition_suppression', 'condition': 'Cold Chills', 'severity_delta': -2}]),
    'Recovery Sleeves': ('Twisted Ankle or Gashed Knee: -2', None),  # becomes Elastic Wrap (handled below)
    # Training: prevention while installed.
    'Pace Practice': ('▶: No -⚡; Prevent Side Stitch; Side Stitch: -2',
                      [{'type': 'condition_prevention', 'condition': 'Side Stitch'}]),
    'Long Run': ('▶▶: No -⚡; Prevent Nausea; Dead Legs: -2',
                 [{'type': 'condition_prevention', 'condition': 'Nausea'}]),
    # Fuel: treatment choices.
    'Energy Chews': ('+⚡⚡ or Dead Legs: -2',
                     [{'type': 'severity_delta', 'condition': 'Dead Legs', 'severity_delta': -2,
                       'choice_group': 'energy_or_condition'}]),
    'Sports Drink': ('+⚡⚡ or Remedy Side Stitch',
                     [{'type': 'remedy', 'condition': 'Side Stitch', 'choice_group': 'energy_or_condition'}]),
    'Orange Slice': ('+⚡⚡ or Remedy Nausea (usable with Nausea)',
                     [{'type': 'remedy', 'condition': 'Nausea', 'choice_group': 'energy_or_condition'}]),
    # Condition text that changes because of the above.
    'Nausea': ('Cannot use Fuel (except to remedy Nausea)', []),
}

for card in cards:
    change = CHANGES.get(card['title'])
    if not change:
        continue
    text, added = change
    card['effect_text'] = text
    if card['title'] == 'Recovery Sleeves':
        # Replaced by Elastic Wrap: attach to one Twisted Ankle or Gashed Knee (both permanent, so it stays).
        card['title'] = 'Elastic Wrap'
        card['effect_components'] = [
            {'type': 'condition_suppression', 'condition': 'Twisted Ankle', 'severity_delta': -2},
            {'type': 'condition_suppression', 'condition': 'Gashed Knee', 'severity_delta': -2}]
    else:
        card['effect_components'] = (card.get('effect_components') or []) + added

out = ROOT / 'simulation/variants/race_cards-coverage.json'
out.write_text(json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(out.name, len(cards), 'cards')
