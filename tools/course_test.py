"""Race the eight major-marathon courses with the draft rules, stopping when someone wins.

python tools/course_test.py [--races 40] [--players 6] [--output output/course-test/results.json]

Every course uses the same seeds, so the hands, shuffles and Forecast match and only the course differs.
"printed" uses each deck's 1-6 Difficulty as is; "halved" uses half, rounded up, the
rule until December 29, 2026. "Random" is the normal shuffled course with its printed 1-6 Difficulty.
"""
import argparse
import collections
import json
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from card_use import BASE, ROOT, Tracked, engine, fast_copy, load_json

COURSES = ROOT / 'simulation/courses/major_courses.json'
TERRAIN_CARDS = ['Hill Repeats', 'Downhill Practice', 'Trail Runs', 'Trail Shoes', 'Road Trainers', 'Form Drills',
                 'Support Insoles']


class CourseSim(Tracked):
    major = None

    def build_course(self):
        super().build_course()  # keeps the random sequence, so later shuffles match across courses
        if self.major:
            for item, mile in zip(self.course, self.major):
                item.update({k: mile[k] for k in ('difficulty', 'surface', 'route', 'elevation')}, setting=mile['name'])


def race(args):
    course, mode, players, seed = args
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=players, seed=seed, race_cards_path='simulation/variants/race_cards-draft.json',
               ai_slot_value=True, **BASE)
    sim = CourseSim(ROOT, cfg)
    if course != 'Random':
        miles = json.loads(COURSES.read_text(encoding='utf-8'))[course]
        if mode == 'halved':
            miles = [{**m, 'difficulty': -(-m['difficulty'] // 2)} for m in miles]
        sim.major = miles
    sim.setup()
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 60, 'too long'
        sim.run_round()
    title = {c['id']: c['title'] for c in sim.cards}
    out = {'course': course, 'mode': mode, 'seed': seed, 'rounds': sim.round, 'won': bool(sim.finish),
           'difficulty': sum(s['difficulty'] for s in sim.course), 'forecast': sim.forecast['id'],
           'winner_seat': next((i for i, r in enumerate(sim.runners) if sim.finish and r['player_id'] == sim.finish[0]), None),
           'winner_energy': next((r['energy'] for r in sim.runners if sim.finish and r['player_id'] == sim.finish[0]), None),
           'dnfs': sum(bool(r.get('dnf')) for r in sim.runners), 'finishers': len(sim.finish)}
    spaces = sorted((min(104, r['quarter_mile_space']) for r in sim.runners), reverse=True)
    out['second_gap'] = spaces[0] - spaces[1]
    out['last_gap'] = spaces[0] - spaces[-1]
    paces, slot, stops, leaders = collections.Counter(), collections.Counter(), collections.Counter(), []
    for e in sim.events:
        p, kind = e['payload'] or {}, e['type']
        if kind == 'PACE_PAYMENT':
            paces[p['selected_pace']] += 1
        elif kind == 'TREAT_PREPARE' and p.get('card') and p['action'] in ('training', 'gear'):
            slot[title[p['card']]] += 1
        elif kind == 'GUT_MOVEMENT_STOP':
            stops['gut'] += 1
        elif kind == 'ROUND_END':
            top = max(p['positions'].values())
            leaders.append({k for k, v in p['positions'].items() if v == top})
    out['lead_changes'] = sum(not (a & b) for a, b in zip(leaders, leaders[1:]))
    held = collections.Counter()
    for cid, n in sim.held.items():
        held[title[cid]] += n
    out.update(paces=dict(paces), gut_stops=stops['gut'],
               slots={t: slot[t] for t in TERRAIN_CARDS}, held={t: held[t] for t in TERRAIN_CARDS})
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--races', type=int, default=40)
    ap.add_argument('--players', type=int, default=6)
    ap.add_argument('--output', default='output/course-test/results.json')
    a = ap.parse_args()
    names = list(json.loads(COURSES.read_text(encoding='utf-8')))
    jobs = [(c, m, a.players, 3001 + i) for i in range(a.races)
            for c, m in [('Random', 'printed')] + [(n, m) for m in ('printed', 'halved') for n in names]]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, jobs, chunksize=2))
    out = ROOT / a.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows), encoding='utf-8')
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r['mode'], r['course']].append(r)
    base = {r['seed']: r['rounds'] for r in groups['printed', 'Random']}
    print(f"{'mode':8}{'course':15}{'diff':>5}{'win rd':>8}{'+/-':>6}{'vs rand':>8}{'gut':>6}{'dnf':>5}{'gap2':>6}{'leads':>6}{'nrg':>5}  pace S/R/P%  no-win")
    for (mode, course), g in groups.items():
        rounds = [r['rounds'] for r in g]
        pc = collections.Counter()
        for r in g:
            pc.update(r['paces'])
        tot = sum(pc.values())
        print(f"{mode:8}{course:15}{st.mean(r['difficulty'] for r in g):5.0f}{st.mean(rounds):8.2f}"
              f"{1.96 * st.stdev(rounds) / len(g) ** .5 if len(g) > 1 else 0:6.2f}"
              f"{st.mean(r['rounds'] - base[r['seed']] for r in g):8.2f}{st.mean(r['gut_stops'] for r in g):6.2f}"
              f"{sum(r['dnfs'] for r in g):5}{st.mean(r['second_gap'] for r in g):6.1f}"
              f"{st.mean(r['lead_changes'] for r in g):6.2f}{st.mean(r['winner_energy'] or 0 for r in g):5.1f}  "
              f"{'/'.join(str(round(100 * pc[p] / tot)) for p in ('Steady', 'Race', 'Push'))}  {sum(not r['won'] for r in g)}")
    print('slotted % of held')
    for key, g in groups.items():
        print(f'{key[0]:8}{key[1]:15}', {t: round(100 * sum(r['slots'][t] for r in g) / max(1, sum(r['held'][t] for r in g))) for t in TERRAIN_CARDS})
