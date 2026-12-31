"""Print-and-cut Race Cards in the designer's style, 2.5 x 3.5 inches, nine to a letter page (needs Chrome).

python tools/print_cards_color.py --sample    one page with a card from every family

Colors, curve, sizes and layout are measured from the designer's five reference cards (180 x 252, one unit = one point).
Numbers and icons are drawn here to match them; swap in the original artwork when there is some.
"""
import argparse
import html
import json
import re
import subprocess

from card_list import BASE_SEVERITY, CHROME, ROOT

SAMPLE = ['TR-009', 'TR-001', 'GE-020', 'GE-019', 'FU-019', 'EV-008', 'EV-006', 'EV-011', 'CO-015']
COLOR = {'Training': '#2279b7', 'Gear': '#7654a3', 'Fuel': '#3b9344', 'Event': '#ea7724', 'Condition': '#ca3e3d'}
CURVE = 'M0 0H176C134 1 112 12 88 52C64 92 42 103 0 103Z'
# Stroke paths for each digit in a 40 x 53 box, before slanting. "7" is a filled shape.
DIGIT = {
    '0': 'M13 6.5H27Q33 6.5 33 12.5V40.5Q33 46.5 27 46.5H13Q7 46.5 7 40.5V12.5Q7 6.5 13 6.5Z',
    '1': 'M9 6.5H23V53', '2': 'M7 18V12.5Q7 6.5 13 6.5H27Q33 6.5 33 12.5V19Q33 23 30 25.5L9 41V46.5H40',
    '3': 'M7 17V12.5Q7 6.5 13 6.5H27Q33 6.5 33 12.5V20Q33 26 27 26H15M27 26Q33 26 33 32V40.5Q33 46.5 27 46.5H13Q7 46.5 7 40.5V36',
    '4': 'M12 0L7 35H40M29 16V53', '5': 'M39 6.5H9L7.5 23.5H27Q33 23.5 33 29.5V40.5Q33 46.5 27 46.5H13Q7 46.5 7 40.5V37',
    '6': 'M33 17V12.5Q33 6.5 27 6.5H13Q7 6.5 7 12.5V40.5Q7 46.5 13 46.5H27Q33 46.5 33 40.5V30Q33 24 27 24H7',
    '8': 'M13 6.5H27Q33 6.5 33 12.5V20Q33 26 27 26H13Q7 26 7 20V12.5Q7 6.5 13 6.5ZM13 26H27Q33 26 33 32V40.5Q33 46.5 27 46.5H13Q7 46.5 7 40.5V32Q7 26 13 26Z',
    '9': 'M7 36V40.5Q7 46.5 13 46.5H27Q33 46.5 33 40.5V12.5Q33 6.5 27 6.5H13Q7 6.5 7 12.5V23Q7 29 13 29H33'}
BOLT = 'M11.2 0L0 11.4H6.2L2.8 20L16 7.6H9.2Z'
SHOE = 'M0 7C3 9 6 7 7 1C8-1 11 0 12 2L22 14C25 18 32 17 34 21C35 24 34 27 31 27H22C12 27 6 18 1 14C-1 12-1 9 0 7ZM2 14C8 20 13 24 22 24H34M12 7L16 5M15 10L19 8M18 13L22 11'
ICON = {  # drawn in card coordinates, line art in the family color
    'Training': f'<g transform="translate(131 17) scale(1.05)"><path d="{SHOE}"/></g><path d="M121 32H127M119 37H129M122 42H132M130 47H143"/>',
    'Gear': f'<path d="M127 24H161Q163 24 163 28V46Q163 51 158 51H156M127 24Q123 24 123 29V46Q123 51 127 51M134 30V18Q134 14 138 14H148Q152 14 152 18V30M138 24V19Q138 18 139 18H147Q148 18 148 19V24"/><g transform="translate(126.500 30) scale(.93 .82)"><path fill="#fff" d="{SHOE}"/></g>',
    'Fuel': '<path d="M139 20V18Q139 15 143 15Q147 15 147 18V20M136 20H150Q151 20 151 23V25H135V23Q135 20 136 20ZM135 25Q134 28 134 31V34Q136 37 134 40V48Q134 52 138 52H148Q152 52 152 48V40Q150 37 152 34V31Q152 28 151 25"/><path d="M146 32L138 40H142.500L140.500 47L148.500 38.500H144Z"/>',
    'Event': '<path d="M145 14L148 22L154 17V25L162 24L157 30.500L161 35L155 37L158 46L150 43L149 50L144 45L139 53L137 44L130 46L133 38L126 36L132 31L126 24L135 25V18L141 22Z"/><path d="M141.500 26H146.500L145.500 38H142.500Z"/><circle cx="144" cy="43" r="1.600"/>',
    'Condition': '<path d="M143 50C132 43 124 36 124 27C124 19 129 15 134 15C139 15 142 18 143 21C144 18 147 15 152 15C158 15 162 20 162 26C162 29 161 32 159 35M124.500 31H134L137 23L141 41L144 31H147L149 28L151 32"/><path fill="#fff" d="M153 36L162 50Q162 52 160 52H146Q144 52 145 50Z"/><path d="M153 41V46M153 48.700V49"/>'}
CSS = """@font-face{font-family:CardFont;src:url(file:///C:/Windows/Fonts/FRADMCN.TTF)}@page{size:letter;margin:.25in .5in}*{box-sizing:border-box}body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{display:grid;grid-template-columns:repeat(3,180pt);grid-auto-rows:252pt;break-after:page}.sheet:last-child{break-after:auto}
.card{position:relative;overflow:hidden;font-family:CardFont,'Arial Narrow',sans-serif;color:#3a3a3c;outline:.4pt solid #bbb;outline-offset:-.2pt}
.card>svg{position:absolute;inset:0;width:180pt;height:252pt}.title{position:absolute;right:13pt;top:68pt;width:92pt;height:30pt;display:flex;align-items:center;justify-content:flex-end;text-align:right;font-size:13.5pt;line-height:12pt}
.effect{position:absolute;left:10pt;right:10pt;bottom:9pt;display:flex;flex-direction:column;align-items:center;gap:1.5pt;text-wrap:balance;font-size:10pt;line-height:12.5pt;text-align:center}
.effect.pill{left:13pt;right:13pt;background:var(--c);color:#fff;border-radius:10pt;padding:3pt 8pt}.or{font-size:8.500pt;line-height:8pt;opacity:.8}.effect svg{height:8.500pt;width:6.800pt;vertical-align:-1.200pt}.effect svg.a{width:13pt;height:7pt;vertical-align:-.500pt}
.p{font-family:'Segoe UI Symbol';font-size:7.500pt;letter-spacing:-.500pt}.no{position:absolute;right:5pt;bottom:2.500pt;font-size:5.500pt;color:#888}"""
SMALL_BOLT = f'<svg viewBox="0 0 16 20"><path fill="#f0c018" d="{BOLT}"/></svg>'
ARROW = '<svg class="a" viewBox="0 0 26 14"><path fill="none" stroke="currentColor" stroke-width="3" d="M1 7H23M17 1.500L23 7L17 12.500"/></svg>'


def effect(text):
    """One line for each part of the Effect, with drawn bolts and arrows and "or" between the choices."""
    text = re.sub(r' (?=[−+]\d)', '\u00a0', html.escape(text, quote=False).replace('-', '−'))
    text = re.sub('(▶+(?:/▶+)*)', r'<span class="p">\1</span>', text)
    text = re.sub('([−+](?:⚡+|→+))', r'<span style="white-space:nowrap">\1</span>', text)
    text = text.replace('⚡', SMALL_BOLT).replace('→', ARROW)
    out = []
    for i, use in enumerate(text.split('; or ')):
        out += ['<div class="or">or</div>'] * (i > 0) + [f'<div>{part}</div>' for part in use.split('; ')]
    return ''.join(out)


def draw(card):
    family, color = card['family'], COLOR[card['family']]
    value = BASE_SEVERITY[card['title']] if family == 'Condition' else card['effort']
    shape = ('<path fill="#fff" d="M1 0H40V10L17 53H3L24.500 12H1Z"/>' if value == 7 else
             f'<path fill="none" stroke="#fff" stroke-width="11.8" stroke-linejoin="miter" d="{DIGIT[str(value)]}"/>')
    if family == 'Condition':
        under = '<g transform="translate(15 76) skewX(-6)" fill="none" stroke="#fff"><rect x="1" y="0" width="15" height="14" rx="2.500" stroke-width="1.300"/><path stroke-width="4" d="M8.500 2.500V11.500M4 7H13"/></g>'
    else:
        under = ''.join(f'<path fill="#f0c018" transform="translate({13.5 + 16 * i} 73.500)" d="{BOLT}"/>' for i in range(card['bolts']))
    pill = ' pill' if family == 'Training' else ''
    return (f'<div class="card" style="--c:{color}"><svg viewBox="0 0 180 252"><path fill="{color}" d="{CURVE}"/>'
            f'<g transform="translate(20 13) skewX(-8) scale(1.04)">{shape}</g>{under}'
            f'<g fill="none" stroke="{color}" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round">{ICON[family]}</g></svg>'
            f'<div class="title">{html.escape(card["printed_title"])}</div><div class="effect{pill}">{effect(card["effect_text"])}</div>'
            f'<div class="no">{card["card_number"]}</div></div>')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--sample', action='store_true', required=True)
    ap.parse_args()
    cards = {c['card_number']: c for c in json.loads((ROOT / 'simulation/variants/race_cards-draft.json').read_text(encoding='utf-8'))}
    page = ROOT / 'DRG-Card-Sample-Color.html'
    page.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: card sample</title><style>{CSS}</style>'
                    f'<div class="sheet">{"".join(draw(cards[n]) for n in SAMPLE)}</div></html>', encoding='utf-8')
    pdf = page.with_suffix('.pdf')
    pdf.unlink(missing_ok=True)  # fails if the PDF is open elsewhere; Chrome would keep the old one silently
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True)
    assert pdf.exists(), 'Chrome did not write the PDF'
