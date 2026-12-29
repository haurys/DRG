"""Do varied surfaces on the marathon decks tame Road Trainers?  python tools/surface_test.py [--races 6]

Same seeds and courses in every arm: every mile Asphalt (how the decks were first read), or the chosen surfaces.
"""
import argparse
import json
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor

from card_use import BASE, ROOT, engine, fast_copy, load_json
from course_test import COURSES, CourseSim

SHOES = {'GE-001', 'GE-002'}


def race(args):
    course, arm, seed = args
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=6, seed=seed, race_cards_path='simulation/variants/race_cards-draft.json',
               ai_slot_value=True, **BASE)
    sim = CourseSim(ROOT, cfg)
    if course != 'Random':
        sim.major = [{**m, 'surface': 'Asphalt'} if arm == 'asphalt' else m for m in load_json(COURSES)[course]]
    sim.setup()
    turns = {r['player_id']: 0 for r in sim.runners}
    pays = dict(turns)
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 80
        for r in sim.runners:
            if any(g['card']['id'] in SHOES if 'card' in g else g.get('id') in SHOES for g in r['equipped_gear']):
                turns[r['player_id']] += 1
                mile = sim.course[min(len(sim.course) - 1, r['quarter_mile_space'] // 4)]
                pays[r['player_id']] += mile['surface'] == 'Asphalt'
        sim.run_round()
    winner = sim.finish[0] if sim.finish else None
    return {'course': course, 'arm': arm, 'rounds': sim.round, 'wearers': sum(t > 0 for t in turns.values()),
            'turns': sum(turns.values()), 'pays': sum(pays.values()), 'winner_wore': turns.get(winner, 0) > 0}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--races', type=int, default=6)
    a = ap.parse_args()
    names = list(load_json(COURSES))
    jobs = [(c, arm, 7001 + i) for i in range(a.races) for c in names for arm in ('asphalt', 'surfaces')]
    jobs += [('Random', 'random', 7001 + i) for i in range(a.races * len(names))]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, jobs, chunksize=2))
    (ROOT / 'output/course-test/surfaces.json').write_text(json.dumps(rows), encoding='utf-8')
    for arm in ('asphalt', 'surfaces', 'random'):
        g = [r for r in rows if r['arm'] == arm]
        total = lambda k: sum(r[k] for r in g)
        print(f"{arm:9} races {len(g)} win round {st.mean(r['rounds'] for r in g):.2f} | shoe turns {total('turns')},"
              f" pay {100 * total('pays') / max(1, total('turns')):.0f}%, energy per wearer {total('pays') / max(1, total('wearers')):.1f}"
              f" | wearers {total('wearers')} of {6 * len(g)}, won {total('winner_wore')}"
              f" = {100 * total('winner_wore') / max(1, total('wearers')):.0f}% each (17% is fair)")
