"""Build race_cards-conditions-proposed.json: the coverage set with the proposed Condition cards (playtest draft).

Pairs with the config options condition_rules: "proposed", condition_limit: 3,
condition_movement_per_condition: 1, condition_movement_untreated_only: true and
condition_direct_effects: false. Every untreated Condition costs -1 movement (rulebook
rule), so the printed -> effects are replaced:
  Dead Legs    -> Race/Push: -Energy
  Side Stitch  -> Push: -Energy
  Hot Spot     -> no extra effect
  Gashed Knee  -> Severity 4; Trail: +2 Difficulty
  Heat Exhaustion text -> "Max Steady" (same effect, matches Twisted Ankle)
Run from the repo root: python simulation/variants/build_condition_proposal.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
subprocess.run([sys.executable, str(ROOT / 'simulation/variants/build_condition_coverage.py')],
               check=True, capture_output=True)
cards = json.loads((ROOT / 'simulation/variants/race_cards-coverage.json').read_text(encoding='utf-8'))

CHANGES = {
    'Dead Legs': ('▶▶/▶▶▶: -⚡', None,
                  [{'type': 'extra_pace_energy', 'pace': ['Race', 'Push'], 'energy_delta': -1}]),
    'Side Stitch': ('▶▶▶: -⚡', None, [{'type': 'extra_pace_energy', 'pace': 'Push', 'energy_delta': -1}]),
    'Hot Spot': ('No extra effect', None, []),
    'Gashed Knee': ('Trail: +2', 4, [{'type': 'difficulty_delta', 'route': ['Trail'], 'difficulty_delta': 2}]),
    'Heat Exhaustion': ('Max ▶', None, None),
}
TYPES = {'▶▶/▶▶▶: -⚡': 'extra_pace_energy', '▶▶▶: -⚡': 'extra_pace_energy',
         'No extra effect': None, 'Trail: +2': 'difficulty_delta'}

for card in cards:
    change = CHANGES.get(card['title'])
    if card['family'] != 'Condition' or not change:
        continue
    text, severity, components = change
    card['effect_text'] = text
    if severity is not None:
        card['severity'] = severity
    if components is not None:
        card['effect_components'] = components
        card['effect_type'] = TYPES[text]

out = ROOT / 'simulation/variants/race_cards-conditions-proposed.json'
out.write_text(json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(out.name, len(cards), 'cards')
