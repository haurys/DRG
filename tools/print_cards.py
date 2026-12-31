"""Print-and-cut deck: all 108 Race Cards in plain black and white, 2.5 x 3.5 inches, nine to a letter page (needs Chrome).

python tools/print_cards.py    writes DRG-Print-and-Cut-Race-Cards.pdf (12 pages)
"""
import html
import json
import re
import subprocess

from card_list import BASE_SEVERITY, CHROME, PERMANENT, ROOT, SAY

FAMILIES = ('Training', 'Gear', 'Fuel', 'Event', 'Condition')
FOOT = {'Training': 'Play for Effort, or slot it', 'Gear': 'Play for Effort, or slot it', 'Fuel': 'Play for Effort, or use it',
        'Event': 'You get the Effort and the Effect'}
CSS = """@page{size:letter;margin:.25in .5in}*{box-sizing:border-box}body{margin:0;font-family:'Segoe UI','Segoe UI Symbol',sans-serif;color:#000;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{display:grid;grid-template-columns:repeat(3,2.5in);grid-auto-rows:3.5in;break-after:page}.sheet:last-child{break-after:auto}
.card{border:.5pt dashed #777;padding:.14in .15in .12in;display:flex;flex-direction:column;overflow:hidden}
.top{display:flex;justify-content:space-between;align-items:center;font-size:8pt;border:1.2pt solid #000;border-radius:3pt;padding:1.5pt 6pt;font-weight:700;letter-spacing:.6pt;text-transform:uppercase}
.top span:last-child{letter-spacing:0;font-weight:400}.Training .top{background:#000;color:#fff}.Gear .top{background:#ddd}.Fuel .top{background:#fff}.Event .top{background:repeating-linear-gradient(135deg,#fff 0 5pt,#ddd 5pt 10pt)}
.Condition .top{border-style:double;border-width:3pt}h2{font-size:14pt;line-height:1.1;margin:7pt 0 0}
.value{display:flex;align-items:center;gap:9pt;margin-top:3pt}.num{text-align:center;min-width:42pt}.num b{display:block;font-size:37pt;line-height:1}.num i{display:block;font-style:normal;font-size:15pt;line-height:1.1;letter-spacing:1pt}
.label{font-size:8.5pt;line-height:1.3}.effect{margin-top:auto;border-top:1.2pt solid #000;padding-top:6pt}.effect div{font-size:12pt;font-weight:600;line-height:1.3;text-wrap:balance}
.a{font-size:17pt;line-height:.7;letter-spacing:-1pt}.nb{white-space:nowrap}.say{font-size:8pt;line-height:1.25;margin:5pt 0 0;color:#222}.foot{font-size:7pt;margin-top:5pt;text-align:center;color:#333}"""


def effect(text):
    """One line for each part of the Effect."""
    text = re.sub(r' (?=[−+]\d)', '\u00a0', html.escape(text or 'No other Effect', quote=False).replace('-', '−'))
    text = re.sub('([−+](?:⚡+|→+))', r'<span class="nb">\1</span>', text)
    text = re.sub('(→+)', r'<span class="a">\1</span>', text)
    return ''.join(f'<div>{part}</div>' for part in text.split('; '))


def draw(card):
    family, title = card['family'], card['title']
    if family == 'Condition':
        value, bolts, label = BASE_SEVERITY[title], '', '<b>Severity</b><br>' + ('Permanent: stays all race' if title in PERMANENT else 'Can heal')
        foot = 'Keep in front of you. Severity slows you every turn.'
    else:
        value, bolts = card['effort'], '⚡' * card['bolts']
        label = '<b>Effort</b><br>' + (f'Pay {card["bolts"]} Energy to play it' if card['bolts'] else 'No bolts to pay')
        if family in ('Training', 'Gear'):
            label += f'<br>Saves {card["bolts"]} a turn if slotted'
        foot = FOOT[family]
    return (f'<div class="card {family}"><div class="top"><span>{family}</span><span>{card["card_number"]}</span></div><h2>{html.escape(card["printed_title"])}</h2>'
            f'<div class="value"><div class="num"><b>{value}</b><i>{bolts}</i></div><div class="label">{label}</div></div>'
            f'<div class="effect">{effect(card["effect_text"])}<p class="say">{html.escape(SAY[title])}</p></div><div class="foot">{foot}</div></div>')


if __name__ == '__main__':
    cards = json.loads((ROOT / 'simulation/variants/race_cards-draft.json').read_text(encoding='utf-8'))
    cards.sort(key=lambda c: (FAMILIES.index(c['family']), c['card_number']))
    assert len({c['card_number'] for c in cards}) == len(cards) == 108
    page = ROOT / 'DRG-Print-and-Cut-Race-Cards.html'
    sheets = ''.join(f'<div class="sheet">{"".join(draw(c) for c in cards[i:i + 9])}</div>' for i in range(0, 108, 9))
    page.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: print-and-cut Race Cards</title><style>{CSS}</style>{sheets}'
                    '<script>document.title+=[...document.querySelectorAll(".card")].filter(c=>c.scrollHeight>c.clientHeight+1||c.scrollWidth>c.clientWidth+1).map(c=>" OVERFLOW "+c.querySelector("h2").textContent).join("")</script></html>', encoding='utf-8')
    dom = subprocess.run([CHROME, '--headless', '--disable-gpu', '--dump-dom', page.as_uri()], check=True, capture_output=True).stdout.decode('utf-8', 'replace')
    assert 'OVERFLOW' not in dom.split('</title>')[0], dom.split('</title>')[0][-300:]  # nothing may be cut off
    pdf = page.with_suffix('.pdf')
    pdf.unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri()], check=True, capture_output=True)
    assert pdf.exists(), 'Chrome did not write the PDF'
