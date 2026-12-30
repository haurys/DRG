"""Best Effort, bolts and Effect for the cards runners rarely slot, with Events giving Effort and Effect.

python tools/slot_card_test.py [--races 200]   every race gives each card a random setup; see card_setup_test.py
python tools/slot_card_test.py --set [--races 40]   the recommended setups (BEST) against today's cards, same seeds
"""
import argparse
import copy
import json
import statistics as st
from concurrent.futures import ProcessPoolExecutor

import card_setup_test as setup_test
from card_use import BASE, ROOT, load_json
from event_test import BOTH, apply_events

BASE.update(BOTH)
CARDS = {c['title']: c for c in load_json(ROOT / 'simulation/variants/race_cards-draft-dec29.json')}


def plus(title, *parts):
    return CARDS[title]['effect_components'] + list(parts)


def gain(n=1, **where):
    return {'type': 'energy_gain', 'energy_delta': n, **where}


DOWN = ['Descent', 'Steep Descent']
EFFECTS = {
    'Weather Shell': {'now': plus('Weather Shell')},
    'Compression Sleeves': {
        'now': plus('Compression Sleeves'),
        'and Race: No -1': plus('Compression Sleeves', {'type': 'pace_preserve', 'pace': 'Race', 'energy_delta': 1}),
        'and Prevent Dead Legs': plus('Compression Sleeves', {'type': 'condition_prevention', 'condition': 'Dead Legs'})},
    'Elastic Wrap': {'now': plus('Elastic Wrap'), 'and Descents +1': plus('Elastic Wrap', gain(elevation=DOWN)),
                     'and Brick/Cobblestone +1': plus('Elastic Wrap', gain(surface=['Brick', 'Cobblestone']))},
    'Downhill Practice': {'now': plus('Downhill Practice'), 'and Descents +1': plus('Downhill Practice', gain(elevation=DOWN))},
    'Intervals': {'now': [gain(pace='Push')], 'Push +2': [gain(2, pace='Push')], 'Race/Push +1': [gain(pace=['Race', 'Push'])]},
}
EFFORT = {'Weather Shell': (4, 5, 6), 'Compression Sleeves': (4, 5, 6), 'Elastic Wrap': (4, 5, 6),
          'Downhill Practice': (4, 5, 6), 'Intervals': (6, 7, 8)}

NOW = {t: (CARDS[t]['effort'], CARDS[t]['bolts'], 'now') for t in EFFECTS}
BEST = {'Weather Shell': (6, 2, 'now'), 'Compression Sleeves': (5, 2, 'now'), 'Elastic Wrap': (5, 2, 'now'),
        'Downhill Practice': (4, 2, 'and Descents +1'), 'Intervals': (6, 2, 'Push +2')}


def apply_setup(cards, setup):
    for card in apply_events(cards, {}, True):
        if card['title'] in setup:
            effort, bolts, effect = setup[card['title']]
            card.update(effort=effort, bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts,
                        effect_components=copy.deepcopy(EFFECTS[card['title']][effect]))
    return cards


# Workers import this file too, so they get the same cards.
setup_test.EFFECTS, setup_test.EFFORT, setup_test.CONDITIONS, setup_test.apply_setup = EFFECTS, EFFORT, {}, apply_setup


def race(args):
    return setup_test.use_race(args)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--races', type=int, default=200)
    ap.add_argument('--set', action='store_true')
    a = ap.parse_args()
    if a.set:
        jobs = [(k, 60000 + i, x) for i in range(a.races) for k in ('marathon', 'random') for x in (NOW, BEST)]
        with ProcessPoolExecutor(10) as pool:
            rows = list(pool.map(race, jobs, chunksize=2))
        for k in ('marathon', 'random'):
            old, new = ([r for r in rows if r['kind'] == k and r['setup'] == x] for x in (NOW, BEST))
            for f in ('rounds', 'gut', 'gap2', 'dnf'):
                d = [b[f] - o[f] for o, b in zip(old, new)]
                print(k, f, f"{st.mean(o[f] for o in old):.2f} -> {st.mean(b[f] for b in new):.2f} (+/-{1.96 * st.stdev(d) / len(d) ** .5:.2f})")
            for c in EFFECTS:
                print(' ', c, ' -> '.join(f"{100 * sum(r['slots'][c] for r in g) / max(1, sum(r['held'][c] for r in g)):.0f}% of {sum(r['held'][c] for r in g)}" for g in (old, new)))
        raise SystemExit
    jobs = [(k, 50000 + i) for i in range(a.races) for k in ('marathon', 'random')]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, jobs, chunksize=2))
    (ROOT / 'output/course-test/slot-cards.json').write_text(json.dumps(rows), encoding='utf-8')
    setup_test.report_use(rows)
