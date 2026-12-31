"""Write DRG-Other-Card-List.pdf: the content of every card that isn't a Race Card (needs Chrome). Information only, no card design.

python tools/other_card_list.py
"""
import html
import json
import re
import subprocess

from card_list import BASE, CHROME, CSS, ROOT

LOAD = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
MARK = {'Steady': '▶', 'Race': '▶▶', 'Push': '▶▶▶'}
# id: (card text, what it does)
FORECAST = {
    'FC-01': ('No weather', 'Nothing.'), 'FC-02': ('No weather', 'Nothing.'),
    'FC-03': ('Sun; Water: -⚡; Overheated +1', 'Lose 1 Energy at each Water marker without Sun protection. New Overheated cards have +1 Severity.'),
    'FC-04': ('Heat; Water: -⚡; Overheated/Dehydrated +1', 'Lose 1 Energy at each Water marker without Heat protection. New Overheated and Dehydrated cards have +1 Severity.'),
    'FC-05': ('Heat from mile 13; Water: -⚡', 'From mile 13 on, lose 1 Energy at each Water marker without Heat protection.'),
    'FC-06': ('Rain; Water: -⚡; Chills +1', 'Lose 1 Energy at each Water marker without Rain protection. New Chills cards have +1 Severity.'),
    'FC-07': ('Cold through mile 12; Water: -⚡; Chills +1', 'Through mile 12, lose 1 Energy at each Water marker without Cold protection. New Chills cards have +1 Severity.'),
    'FC-08': ('Wind; Water: -⚡; Packs protected', 'Lose 1 Energy at each Water marker without Wind protection. Being in a Pack protects you.')}


def cell(s):
    return re.sub(r'(?<![\w-])-(?=[⚡→\d])', '−', html.escape(str(s)))


def table(heads, widths, rows, center=()):
    k = lambda i: ' class="c"' if i in center else ''
    return ('<table><colgroup>' + ''.join(f'<col style="width:{w}%">' for w in widths) + '</colgroup><thead><tr>'
            + ''.join(f'<th{k(i)}>{h}</th>' for i, h in enumerate(heads)) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td{k(i)}>{cell(c)}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table>')


def section(title, note, body, first=False):
    return f'<section{" class=first" if first else ""}><h2>{title}</h2><p>{note}</p>{body}</section>'


def build():
    forecast, course, majors = LOAD('simulation/variants/forecast_cards.json'), LOAD('data/course_cards.json'), LOAD('simulation/courses/major_courses.json')
    assert [f['id'] for f in forecast] == list(FORECAST) and len(course) == 60
    assert all(len(re.findall("[A-Za-z][A-Za-z'-]*", text)) <= 5 for text, _ in FORECAST.values())
    out = [section('Pace Card (1, shared)', 'One card for the table. Each player is a color and puts their Pace token on the speed they choose.', table(
        ('Pace', 'Symbol', 'Movement', 'Energy cost'), (25, 25, 25, 25),
        [(n, MARK[n], f'+{p["modifier"]}', '⚡' * -p['energy_cost'] or '0') for n, p in BASE['pace'].items()], (1, 2, 3))
        + '<p>Formula, if you want it on the card: Movement = Effort + Pace − Difficulty − Severity</p>', True)]
    out.append(section('Forecast Cards (8)', 'Draw one at setup. It lasts the whole race.', table(
        ('Number', 'Card', 'Card text', 'What it does'), (10, 19, 27, 44),
        [(f['id'], f['title'], *FORECAST[f['id']]) for f in forecast]), True))
    out.append(section('Start/Finish Card (1)', 'Goes at one end of the course.', table(('Part', 'Information'), (20, 80), [
        ('Start', 'Runners begin here, before mile 1.'),
        ('Finish', 'One space past the end of mile 26. It has no Difficulty. You need movement left to reach it.'),
        ('If runners tie', 'Most Effort in hand, then most Energy, then unused Will.')])))
    out.append(section('Markers and tokens', 'Markers sit at the end of these miles. They are the same on every course.', table(
        ('Piece', 'How many', 'Information'), (20, 14, 66), [
            ('Water marker', 6, 'Miles 4, 8, 12, 16, 20, 24'), ('Aid marker', 3, 'Miles 8, 16, 24'),
            ('Gut Check marker', 3, 'Mile 10: 25 Effort and 4 Energy. Mile 18: 30 and 2. Mile 23: 35 and 1.'),
            ('Runner token', '1 a player', 'In the player\'s color, on the course'), ('Pace token', '1 a player', 'In the player\'s color, on the Pace Card'),
            ('Will token', '1 a player', 'Used once per race'), ('Energy tracker', '1 a player', 'Starts at 18, with no maximum')], (1,)), True))
    out.append(section('Course Cards (30)', 'Each card has two sides of the road, A and B. Each side is one mile of 4 spaces. A game uses 13 cards.', table(
        ('Card', 'Side', 'Setting', 'Surface', 'Route', 'Elevation', 'Difficulty'), (10, 8, 24, 17, 15, 16, 10),
        [(c['course_card_id'] if c['side'] == 'A' else '', c['side'], c['setting'], c['surface'], c['route'], c['elevation'], c['difficulty']) for c in course], (1, 6)).replace('<table>', '<table class="course">')))
    for i, (race, miles) in enumerate(majors.items()):
        assert [m['mile'] for m in miles] == list(range(1, 27))
        rows = [(n + 1, *(v for m in (miles[n], miles[25 - n]) for v in (m['mile'], m['name'], m['elevation'], m['surface'], m['difficulty']))) for n in range(13)]
        out.append(section(f'{race} Marathon (13 cards)', 'Each card has one outbound mile and one return mile. Lay the cards in number order.', table(
            ('Card', 'Mile', 'Outbound', 'Elevation', 'Surface', 'Diff.', 'Mile', 'Return', 'Elevation', 'Surface', 'Diff.'),
            (5.5, 5.5, 18, 9.5, 9.5, 5, 5.5, 18, 9.5, 9.5, 5), rows, (0, 1, 5, 6, 10)), first=i % 2 == 1).replace('<table>', '<table class="race">'))
    extra = ('section.first{margin-top:12pt}td{padding:2.300pt 4pt;font-size:9pt;line-height:1.250}.race td,.race th{font-size:7.600pt;padding:2.200pt 3pt;line-height:1.200}'
             '.course tbody tr:nth-child(odd){break-after:avoid}h2{font-size:13pt}td:first-child{font-weight:600}')
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: other cards</title><style>{CSS}{extra}</style>'
            f'<h1>Downtown Run Game: Other Cards</h1><p>The information for every card that isn\'t a Race Card. December 31, 2026.</p>{"".join(out)}</html>')


if __name__ == '__main__':
    page = ROOT / 'DRG-Other-Card-List.html'
    page.write_text(build(), encoding='utf-8')
    pdf = page.with_suffix('.pdf')
    pdf.unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri()], check=True, capture_output=True)
    assert pdf.exists()
