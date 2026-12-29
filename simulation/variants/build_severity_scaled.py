"""Build race_cards-severity-scaled.json: the proposed Condition set with Severity on a 1-3 scale (playtest draft).

Tests the original equation, Movement = Effort + Pace - Difficulty - Severity, with Severity
sized to subtract directly. Pair with the config option condition_severity set to SEVERITY below.
Run from the repo root: python simulation/variants/build_severity_scaled.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEVERITY = {
    'Hot Spot': 1, 'Blister': 1, 'Tight Calf': 1, 'Side Stitch': 1,
    'Cramp': 2, 'Sore Feet': 2, 'Nausea': 2, 'Gashed Knee': 2, 'Dead Legs': 2, 'Dehydrated': 2, 'Cold Chills': 2,
    'Twisted Ankle': 3, 'Heat Exhaustion': 3,
}

if __name__ == '__main__':
    subprocess.run([sys.executable, str(ROOT / 'simulation/variants/build_condition_proposal.py')],
                   check=True, capture_output=True)
    cards = json.loads((ROOT / 'simulation/variants/race_cards-conditions-proposed.json').read_text(encoding='utf-8'))
    for card in cards:
        if card['family'] == 'Condition':
            card['severity'] = SEVERITY[card['title']]
    out = ROOT / 'simulation/variants/race_cards-severity-scaled.json'
    out.write_text(json.dumps(cards, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(out.name, len(cards), 'cards')
