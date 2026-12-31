"""Write DRG-Race-Card-List.html and .pdf (needs Chrome): all 108 current Race Cards by family.

python tools/card_list.py
"""
import collections
import html
import json
import re
import subprocess
from pathlib import Path

from card_use import BASE

ROOT = Path(__file__).resolve().parents[1]
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
BASE_SEVERITY = BASE['condition_severity']
TREAT = 'Or attach it to lower {} you already have by 2.'
# Plain-language description of each Effect, by title.
SAY = {
    'Long Run': 'Racing costs you 1 less Energy. Stops Nausea. Lowers Dead Legs by 2.',
    'Base Miles': 'Gain 1 Energy each turn at Steady. Lowers Dead Legs or Tight Calf by 1.',
    'Negative Split': 'Gain 1 Energy each turn at Race.', 'Tempo Run': 'Gain 1 Energy each turn at Steady.',
    'Intervals': 'Gain 2 Energy each turn at Push.',
    'Hill Repeats': 'Inclines are 2 easier. Steep Inclines are 1 easier.',
    'Strength Training': 'Adds 1 Effort at Gut Checks. Lowers Cramp or Tight Calf by 1.',
    'Pace Practice': 'Steady costs 1 less Energy, which helps when Dehydrated. Stops Side Stitch, or lowers one you have by 2.',
    'Trail Runs': 'Gain 1 Energy each turn you start on a Trail or Rolling mile.',
    'Form Drills': 'Gain 1 Energy each turn you start on a Flat mile. Lowers Hot Spot or Sore Feet by 1.',
    'Downhill Practice': 'Descents are 2 easier and Steep Descents 1 easier. Gain 1 Energy each turn you start on either.',
    'Mental Toughness': 'Adds 3 Effort at Gut Checks.',
    'Road Trainers': 'Shoes. Gain 1 Energy each turn you start on Asphalt.',
    'Running Socks': 'Stops Blister. ' + TREAT.format('a Blister'),
    'Cushion Trainers': 'Shoes. Gain 1 Energy each turn at Steady. Stops Dead Legs.',
    'Trail Shoes': 'Shoes. Gain 1 Energy each turn you start on a Trail or Rolling mile. Stops Twisted Ankle.',
    'All-Weather Cap': 'Hot or rainy weather costs you no Energy. Stops Overheated.',
    'Tempo Trainers': 'Shoes. Gain 1 Energy each turn at Steady or Race. Discard after 5 turns.',
    'Tech Shirt': 'Hot or cold weather costs you no Energy. Stops Chills.',
    'Split Shorts': 'Gain 1 Energy each turn at Steady.',
    'Glare Shades': 'Sunny weather costs you no Energy. Stops Gashed Knee.',
    'Carbon Racers': 'Shoes. Gain 2 Energy each turn at Race or Push. Discard after 3 turns.',
    'Hydration Belt': 'Gain 1 Energy at every Water marker. Stops Dehydrated.',
    'Weather Shell': 'Rain or wind costs you no Energy. Stops Chills. ' + TREAT.format('Chills'),
    'Anti-Chafe': 'Stops Hot Spot. ' + TREAT.format('a Hot Spot'),
    'Singlet': 'Hot weather costs you no Energy. Stops Overheated.',
    'Pace Watch': 'Gain 1 Energy each turn. Discard after 2 turns.',
    'Elastic Wrap': 'Stops Twisted Ankle and Gashed Knee. ' + TREAT.format('one of them'),
    'Pace Band': 'Adds 2 Effort at Gut Checks.',
    'Compression Sleeves': 'Stops Cramp and Tight Calf. ' + TREAT.format('a Tight Calf'),
    'Support Insoles': 'Gain 1 Energy each turn you start on Concrete. Stops Sore Feet. ' + TREAT.format('Sore Feet'),
    **dict.fromkeys(('Energy Gel', 'Snack Bar', 'Gummy Bears'), 'Gain 2 Energy.'),
    **{t: f'Gain 2 Energy, or {what}.' for t, what in {
        'Energy Chews': 'lower Dead Legs by 2', 'Banana': 'lower Tight Calf by 2',
        'Water Bottle': 'lower Overheated by 2', 'Sports Drink': 'cure Side Stitch', 'Electrolytes': 'cure Dehydrated',
        'Salt Tabs': 'cure Cramp', 'Orange Slice': 'cure Nausea'}.items()},
    **dict.fromkeys(('Tailwind', 'Sun Break', 'Clear Road', 'Dog Escort'), 'Move 1 extra space.'),
    'Perfect Rhythm': 'Move 2 extra spaces.', 'Good Line': 'Ignore Difficulty for your whole move.',
    'Cool Breeze': 'Gain 1 Energy.', 'Feeling Good': 'Gain 2 Energy.', 'Second Wind': 'Gain 3 Energy.',
    'Crowd Support': 'You and another runner each gain 1 Energy.',
    'High Five': 'You and another runner each gain 1 Energy. In a Pack, choose someone in it.',
    'Friendly Rival': 'Move 1 extra space. Another runner moves 1 extra next round.',
    'Helpful Runner': 'Another runner moves 1 extra space next round.',
    'Headwind': 'Lose 1 Energy. Another runner moves 3 fewer spaces next round.',
    'Potholes': 'Lose 1 Energy. Another runner chooses: lose 2 Energy now, or move 3 fewer spaces next round.',
    'Wild Goose Chase': 'Move 1 fewer space. Another runner chooses: lose 2 Energy now, or move 3 fewer spaces next round.',
    'Untied Lace': "Move 1 fewer space. Next round, another runner moves 2 fewer spaces and can't join a Pack.",
    'Hot Spell': 'Everyone loses 1 Energy next round, unless their Gear protects them from Heat.',
    'Cold Snap': 'Everyone loses 1 Energy next round, unless their Gear protects them from Cold.',
    'Congestion': 'Everyone moves 1 fewer space next round.',
    'Crosswind': 'Everyone on your mile loses 1 Energy, including you.',
    'Sudden Rain': 'The next mile ahead of you is 1 harder for everyone, for 4 rounds.',
    **dict.fromkeys(('Dropped Gel', 'Too Many Donuts'), 'Lose 1 Energy.'),
    **dict.fromkeys(('Uneven Pavement', 'Distracting Sign'), 'Choose: move 1 fewer space, or lose 1 Energy.'),
    'Crowd Surge': 'Move 1 fewer space.', **dict.fromkeys(('Wrong Turn', 'Shoe Malfunction'), 'Move 2 fewer spaces.'),
    'Porta-Potty': 'Move 2 fewer spaces, but gain 1 Energy.',
    'Cramp': "You can't Push.", 'Twisted Ankle': "You can't Race or Push.", 'Heat Exhaustion': "You can't Race or Push.",
    **dict.fromkeys(('Tight Calf', 'Blister', 'Side Stitch'), 'Push costs 1 more Energy.'),
    **dict.fromkeys(('Dead Legs', 'Cold Chills'), 'Race and Push cost 1 more Energy.'),
    'Dehydrated': 'Every Pace costs 1 more Energy.', 'Hot Spot': 'Severity only.',
    'Sore Feet': 'Concrete miles are 2 harder.', 'Gashed Knee': 'Trail miles and Descents are 2 harder.',
    'Nausea': "You can't use Fuel for its Effect, except to cure Nausea."}
PERMANENT = {'Blister', 'Hot Spot', 'Tight Calf', 'Dead Legs', 'Sore Feet', 'Twisted Ankle', 'Gashed Knee'}
INTRO = {
    'Training': 'Play for Effort, or slot it for its Effect. Slotted bolts save that much Energy every turn.',
    'Gear': 'Play for Effort, slot it for its Effect, or attach it to a Condition it treats. Slotted bolts save Energy every turn.',
    'Fuel': 'Play for Effort, or use it for one part of its Effect.',
    'Event': 'The wild cards: you always get the Effort and the Effect, good or bad, and pay the bolts.',
    'Condition': 'Not played. It stays in front of you, and its Severity comes off your movement every turn until you treat it.'}
KINDS = {'good': 'Good Events', 'bad': 'Bad Events', 'rival': 'Rival Events', None: None}
CSS = """@page{size:letter;margin:.5in}*{box-sizing:border-box}body{font:9.5pt/1.3 'Segoe UI','Segoe UI Symbol',sans-serif;color:#111;margin:0}
h1{font-size:20pt;margin:0 0 2pt}h2{font-size:14pt;margin:0;border-bottom:2pt solid #111}h2 span{font-size:10pt;font-weight:400;float:right;padding-top:4pt}
p{margin:4pt 0 6pt}section{break-before:page}section.first{break-before:auto;margin-top:16pt}table{width:100%;border-collapse:collapse;table-layout:fixed}thead{display:table-header-group}
th{text-align:left;font-size:8.5pt;border-bottom:1pt solid #111;padding:3pt 4pt}td{padding:3pt 4pt;border-bottom:.5pt solid #bbb;vertical-align:top}
tr{break-inside:avoid}.c{text-align:center}.k td{font-weight:700;background:#eee;border-bottom:1pt solid #111;break-after:avoid}
.t{font-weight:700}.sum td,.sum th{width:auto}"""


def build():
    cards = json.loads((ROOT / 'simulation/variants/race_cards-draft.json').read_text(encoding='utf-8'))
    esc = lambda s: re.sub(r' (?=[−+]\d)', '\u00a0', html.escape(s).replace('-', '−')) if s else '—'
    sections, summary, listed = [], [], 0
    for family in INTRO:
        group = [c for c in cards if c['family'] == family]
        condition = family == 'Condition'
        effort, bolts = (sum(c.get(k) or 0 for c in group) for k in ('effort', 'bolts'))
        summary.append((family, len(group), '—' if condition else effort, '—' if condition else bolts))
        rows = []
        for kind in KINDS:
            part = [c for c in group if c.get('event_balance') == kind]
            if not part:
                continue
            if kind:
                rows.append(f'<tr class="k"><td colspan="6">{KINDS[kind]} ({len(part)})</td></tr>')
            same = collections.defaultdict(list)
            for c in part:
                same[c['title'], c.get('effort'), c.get('bolts'), c['effect_text']].append(c)
            for (title, value, bolt, text), copies in same.items():
                listed += len(copies)
                numbers = '<br>'.join(sorted(c['card_number'].replace('-', '‑') for c in copies))
                third = ('Permanent' if title in PERMANENT else 'Can heal') if condition else '⚡' * bolt or '0'
                rows.append(f'<tr><td>{numbers}</td><td class="t">{html.escape(copies[0]["printed_title"])}</td><td class="c">'
                            f'{BASE_SEVERITY[title] if condition else value}</td><td class="c">{third}</td>'
                            f'<td>{esc(text)}</td><td>{html.escape(SAY[title])}</td></tr>')
        total = f'{len(group)} cards' + ('' if condition else f' · {effort} Effort · {bolts} bolts')
        first = ' class="first"' if family in ('Training', 'Condition') else ''  # these share a page
        name = {'Event': 'Events', 'Condition': 'Conditions'}.get(family, family)
        sections.append(f'<section{first}><h2>{name}<span>{total}</span></h2><p>{INTRO[family]}</p><table><colgroup>'
                        f'<col style="width:9%"><col style="width:17%"><col style="width:{9 if condition else 7}%">'
                        f'<col style="width:{11 if condition else 7}%"><col style="width:25%"><col></colgroup><thead><tr><th>Number</th><th>Card</th>'
                        f'<th class="c">{"Severity" if condition else "Effort"}</th><th class="c">{"Lasts" if condition else "Bolts"}</th>'
                        f'<th>Effect on the card</th><th>What it does</th></tr></thead><tbody>{"".join(rows)}</tbody></table></section>')
    assert listed == len(cards) == 108
    table = ''.join(f'<tr><td class="t">{f}</td><td class="c">{n}</td><td class="c">{e}</td><td class="c">{b}</td></tr>' for f, n, e, b in summary)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: Race Cards</title><style>{CSS}</style>
<h1>Downtown Run Game: Race Cards</h1><p>All 108 Race Cards. Playtest set, December 31, 2026.</p>
<table class="sum"><thead><tr><th>Family</th><th class="c">Cards</th><th class="c">Total Effort</th><th class="c">Total bolts</th></tr></thead>{table}</table>
<p style="margin-top:8pt"><b>Symbols:</b> ⚡ Energy · → one space · ▶ Steady · ▶▶ Race · ▶▶▶ Push. <b>Runner</b> is another runner you choose. <b>Everyone</b> includes you.
A number after a Condition's name lowers its Severity. <b>Remedy</b> takes it to 0. <b>Prevent</b> stops a Condition you draw while the card is slotted. <b>Prevent/−2</b> means slot it to prevent, or attach it to lower by 2. <b>Keep ⚡</b> means don't pay 1 Energy you would have lost.</p>
{''.join(sections)}</html>"""


if __name__ == '__main__':
    page = ROOT / 'DRG-Race-Card-List.html'
    page.write_text(build(), encoding='utf-8')
    (ROOT / 'DRG-Race-Card-List.pdf').unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    f"--print-to-pdf={ROOT / 'DRG-Race-Card-List.pdf'}", page.as_uri()], check=True, capture_output=True)
