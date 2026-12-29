"""Random 30-card course: halved Difficulty (the rule until December 29, 2026), printed 1-8, and printed capped at 6. Stops at the win.

python tools/random_difficulty_test.py --players 6 --races 60
Same seeds in every mode, so only Difficulty differs.
"""
import argparse
import collections
import json
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor

from card_use import BASE, ROOT, Tracked, engine, fast_copy, load_json

# Sides printed above 6 when this test was run; data/course_cards.json has been capped at 6 since.
ORIGINAL = {'C-09-B': 8, 'C-25-B': 7, 'C-29-B': 8, 'C-30-B': 8}
MODES = {'halved': (2, 8), 'cap6': (1, 6), 'full': (1, 8)}


def race(args):
    mode, players, seed = args
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    divisor, cap = MODES[mode]
    cfg.update(player_count=players, seed=seed, race_cards_path='simulation/variants/race_cards-draft.json',
               ai_slot_value=True, **BASE)
    sim = Tracked(ROOT, cfg)
    for side in sim.course_cards:
        printed = min(cap, ORIGINAL.get(side['id'], side['difficulty']))
        side['difficulty'] = -(-printed // divisor)
    sim.setup()
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 80, 'too long'
        sim.run_round()
    moves = [e['payload'] for e in sim.events if e['type'] == 'MOVE']
    spaces = sorted((min(104, r['quarter_mile_space']) for r in sim.runners), reverse=True)
    lost, gross = 0, 0
    for m in moves:
        gross += m['total_effort'] + m['pace_modifier']
        lost += m['starting_effective_difficulty']
    return {'mode': mode, 'players': players, 'seed': seed, 'rounds': sim.round, 'won': bool(sim.finish),
            'difficulty': sum(s['difficulty'] for s in sim.course), 'max': max(s['difficulty'] for s in sim.course),
            'moves': len(moves), 'stuck': sum(m['quarter_miles'] == 0 for m in moves),
            'stuck_at': dict(collections.Counter(m['starting_printed_difficulty'] for m in moves if m['quarter_miles'] == 0)),
            'moves_at': dict(collections.Counter(m['starting_printed_difficulty'] for m in moves)),
            'gross': gross, 'lost': lost, 'dnf': [r['dnf_reason'] for r in sim.runners if r.get('dnf')],
            'gut_stops': sum(e['type'] == 'GUT_MOVEMENT_STOP' for e in sim.events), 'gap2': spaces[0] - spaces[1]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--players', type=int, default=6)
    ap.add_argument('--races', type=int, default=60)
    a = ap.parse_args()
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, [(m, a.players, 3001 + i) for i in range(a.races) for m in MODES], chunksize=2))
    out = ROOT / f'output/course-test/random-difficulty-{a.players}p.json'
    out.write_text(json.dumps(rows), encoding='utf-8')
    base = {r['seed']: r['rounds'] for r in rows if r['mode'] == 'halved'}
    ci = lambda x: 1.96 * st.stdev(x) / len(x) ** .5 if len(x) > 1 else 0
    for mode in MODES:
        g = [r for r in rows if r['mode'] == mode]
        n = [r['rounds'] for r in g]
        d = [r['rounds'] - base[r['seed']] for r in g]
        at, stuck = collections.Counter(), collections.Counter()
        for r in g:
            at.update(r['moves_at'])
            stuck.update(r['stuck_at'])
        moves = sum(r['moves'] for r in g)
        print(f"{a.players}p {mode:7} diff {st.mean(r['difficulty'] for r in g):.0f} win {st.mean(n):.2f} "
              f"range {min(n)}-{max(n)} vs halved {st.mean(d):+.2f}+/-{ci(d):.2f} | stuck {100 * sum(r['stuck'] for r in g) / moves:.1f}% "
              f"| difficulty takes {100 * sum(r['lost'] for r in g) / sum(r['gross'] for r in g):.0f}% | gut/race {st.mean(r['gut_stops'] for r in g):.2f} "
              f"| dnf {sum(len(r['dnf']) for r in g)}/{a.players * len(g)} {dict(collections.Counter(x for r in g for x in r['dnf']))} "
              f"| gap2 {st.mean(r['gap2'] for r in g):.1f} | no win {sum(not r['won'] for r in g)}")
        print('   stuck % by mile Difficulty', {k: f'{100 * stuck[k] / at[k]:.0f}% of {at[k]}' for k in sorted(at)})
