"""The shared Pace Card, 6 x 4 inches, in the designer's layout and colors (needs Chrome).  python tools/print_pace_card.py

One unit = one point (432 x 288). Each player is a color, with a ring of that color on every row for their token.
Also writes DRG-Pace-Card.svg, with live text, to open in Adobe Illustrator.
"""
import subprocess

from card_list import BASE, CHROME, ROOT

# Eight of the designer's fourteen player colors, picked to be easy to tell apart.
PLAYERS = ('#f8d90d', '#f47521', '#b31f24', '#54a946', '#21409a', '#88246f', '#7d5722', '#282828')
ARROWS = {'Steady': 1, 'Race': 2, 'Push': 3}
DARK, GOLD, GREY = '#3a3a3c', '#f0c018', '#8a8a8c'
BOLT = 'M11.2 0L0 11.4H6.2L2.8 20L16 7.6H9.2Z'


def row(name, pace, top):
    mid, cost = top + 29, -pace['energy_cost']
    out = (f'<text x="19" y="{mid + 3}" font-size="23" fill="{DARK}">{name}</text><text x="88" y="{mid + 2}" font-size="13" fill="{GREY}">(+{pace["modifier"]})</text>'
           + ''.join(f'<path fill="{DARK}" d="M{116 + 17 * i} {mid - 15}l16 9.500l-16 9.500z"/>' for i in range(ARROWS[name]))
           + f'<text x="19.500" y="{mid + 20}" font-size="12" fill="{DARK}">{"Costs" if cost else "Costs no Energy"}</text>'
           + ''.join(f'<path fill="{GOLD}" stroke="{DARK}" stroke-width=".8" transform="translate({50 + 12 * i} {mid + 8.5}) scale(.68)" d="{BOLT}"/>' for i in range(cost)))
    return out + ''.join(f'<circle cx="{188 + 30.7 * i:.1f}" cy="{mid}" r="12.500" fill="#ffffff" stroke="{c}" stroke-width="3.500"/>' for i, c in enumerate(PLAYERS))


if __name__ == '__main__':
    rows = ''.join(row(name, pace, 86 + 67 * i) + (f'<rect x="17" y="{149.5 + 67 * i}" width="400" height="4" rx="2" fill="{GOLD}"/>' if i < 2 else '')
                   for i, (name, pace) in enumerate(BASE['pace'].items()))
    page = ROOT / 'DRG-Print-and-Cut-Pace-Card.html'
    art = (f'<path fill="{DARK}" d="M0 0H312C228 2 214 18 176 44C134 72 78 80 0 80Z"/><text transform="translate(19 50) skewX(-9)" font-family="HEAVY" font-size="41" fill="{GOLD}">Pace</text>'
           f'<text x="297" y="35" font-size="17" text-anchor="middle" fill="{DARK}">Choose how fast to run.</text>'
           f'<text x="418" y="53" font-size="12.500" text-anchor="end" fill="{GREY}">Movement = Effort + Pace − Difficulty − Severity</text>{rows}')
    (ROOT / 'DRG-Pace-Card.svg').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="432pt" height="288pt" viewBox="0 0 432 288" font-family="FranklinGothic-DemiCond, \'Franklin Gothic Demi Cond\', \'Franklin Gothic Demi Cond\', \'Arial Narrow\', sans-serif">'
        + art.replace('HEAVY', "FranklinGothic-Heavy, 'Franklin Gothic Heavy', sans-serif") + '</svg>\n', encoding='utf-8')
    page.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: Pace Card</title><style>@font-face{font-family:CardFont;src:url(file:///C:/Windows/Fonts/FRADMCN.TTF)}'
                    '@font-face{font-family:Heavy;src:url(file:///C:/Windows/Fonts/FRAHV.TTF)}@page{size:letter;margin:.5in}body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}'
                    'svg{display:block;width:6in;height:4in;outline:.5pt dashed #777;font-family:CardFont}</style><svg viewBox="0 0 432 288">'
                    + art.replace('HEAVY', 'Heavy') + '</svg></html>', encoding='utf-8')
    pdf = page.with_suffix('.pdf')
    pdf.unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri()], check=True, capture_output=True)
    assert pdf.exists()
