#!/usr/bin/env python3
"""One ASCII engraving per Moscow date."""
from datetime import date, datetime, timedelta, timezone
from math import atan2, cos, hypot, sin
from pathlib import Path
from random import Random
from xml.sax.saxutils import escape

START = date(2026, 12, 16)
MOSCOW = timezone(timedelta(hours=3), 'MSK')
INK, RED, IVORY = '#09080a', '#ff343f', '#fff1d6'
OUTPUT = Path(__file__).resolve().parent / 'output' / 'doodle.svg'


def eye(x, y):
    r, a = hypot(x, y), atan2(y, x)
    lid = 15 * (1 - (abs(x) / 33) ** 1.65)
    edge = lid - abs(y)
    if hypot(x + 4, y + 4) <= 2 or (x, y) == (5, 4):
        return '@', IVORY
    if r < 5.5:
        return ' ', INK
    if r < 13:
        if r < 7 or r > 11.8:
            return '@', RED
        return '+*#%@'[int(2 + 1.4 * cos(24 * a) + .6 * sin(4 * r))], RED
    if abs(edge) <= 1.25:
        return '#', IVORY
    if edge > 0:
        return '.:+*'[min(3, int(edge / 2))], IVORY
    if abs(edge + 4) < .85 and abs(x) < 30:
        return '+', RED
    if abs(y) >= 20 and r <= 30 and cos(32 * a) > (r - 21) / 10:
        return ('*' if r < 26 else '.'), IVORY
    return ' ', INK


def flower(day):
    rng = Random(day.isoformat())
    petals = rng.randint(4, 12)
    phase, twist = rng.uniform(0, 6.28), rng.uniform(-.11, .11)
    frequency = rng.uniform(.65, 1.35)

    def sample(x, y):
        r = hypot(x, y)
        a = petals * (atan2(y, x) + phase + twist * r / petals)
        lobe = cos(a)
        if r > 25 + 7 * lobe:
            return ' ', INK
        wave = sin(frequency * r + 4 * lobe) + cos(.55 * r - 3 * cos(2 * a))
        return ' .:-=+*#@'[round((wave + 2) * 2)], IVORY if wave > 1 else RED

    return sample


def svg(day):
    number = (day - START).days + 1
    sample = eye if number == 1 else flower(day)
    title = 'The first eye' if number == 1 else 'Interference flower'
    lines = []
    for y in range(-32, 33, 2):
        row = [sample(x, y) for x in range(-34, 35)]
        for color in (RED, IVORY):
            text = ''.join(c if ink == color else ' ' for c, ink in row)
            if text.strip():
                lines.append(f'<text x="12" y="{147 + 4*y}" fill="{color}" '
                             f'textLength="276" lengthAdjust="spacingAndGlyphs">{escape(text)}</text>')
    art = '\n'.join(lines)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300">
<title>{title} — Day {number:03d} — {day}</title>
<rect width="300" height="300" fill="{INK}"/>
<g font-family="monospace" font-size="7" font-weight="bold" xml:space="preserve">
{art}
</g>
<text x="150" y="291" text-anchor="middle" font-family="monospace" font-size="8" letter-spacing="2" fill="{IVORY}">DAY {number:03d}</text>
</svg>
'''


if __name__ == '__main__':
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(svg(datetime.now(MOSCOW).date()), encoding='utf-8')
