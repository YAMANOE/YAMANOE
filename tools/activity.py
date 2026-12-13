"""Render the public GitHub calendar into the rally. Standard library only."""
import argparse
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

CALENDAR_URL = 'https://github.com/users/YAMANOE/contributions'
TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/crew/rally.svg'
COLORS = ('#3b3530', '#88401e', '#cc571f', '#ff8726', '#ffdf8e')


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if 'data-date' not in cell or 'data-level' not in cell:
            return
        day = date.fromisoformat(cell['data-date'])
        level = cell['data-level']
        if level not in ('0', '1', '2', '3', '4') or day in self.days:
            raise ValueError(f'Invalid or duplicate contribution level on {day}')
        self.days[day] = level

    def read(self, source, today):
        self.feed(source)
        self.close()
        days = sorted(d for d in self.days if d <= today)
        if len(days) < 365 or (today - days[-1]).days > 1:
            raise ValueError('Missing or stale public calendar. Keeping the last rally.')
        first = days[-365]
        if days[-1] - first != timedelta(days=364):
            raise ValueError('Incomplete public calendar. Keeping the last rally.')
        return first, ''.join(self.days[d] for d in days[-365:])


def title(first, levels):
    last = first + timedelta(days=len(levels)-1)
    days = len(levels) - levels.count('0')
    return f'Agent rally. Four robots pass the cube over my GitHub contributions. {days} active days from {first} to {last}.'


def tiles(first, levels):
    # GitHub's week starts on Sunday. Match its column breaks on the court.
    offset = (first.weekday() + 1) % 7
    cols = (len(levels) + offset + 6) // 7
    def point(x, z):
        perspective = 1 / (1.177 - .177*z/7)
        return f'{500+(x/cols-.5)*930*perspective:.1f},{531+40.5*z*perspective:.1f}'

    shapes = [[] for _ in COLORS]
    corners = ((.08,.13),(.2,.065),(.8,.065),(.92,.13),
               (.92,.87),(.8,.935),(.2,.935),(.08,.87))
    for i, level in enumerate(levels):
        x, z = divmod(i + offset, 7)
        shape = 'M' + ' '.join(point(x+u, z+v) for u,v in corners) + 'Z'
        shapes[int(level)].append(shape)
    paths = [''.join(group) for group in shapes]
    all_cells = ''.join(paths)
    floor = f'<path transform="translate(0 3)" fill="#0b0908" stroke="#0b0908" stroke-width="2" d="{all_cells}"/>'
    floor += ''.join(f'<path fill="{color}" d="{d}"/>' for color,d in zip(COLORS,paths) if d)
    mask = f'<path d="{all_cells}"/>'
    return mask, floor


def footer(first, levels):
    last = first + timedelta(days=len(levels)-1)
    active = len(levels) - levels.count('0')
    span = f'{first:%b %d, %Y} – {last:%b %d, %Y}'.upper()
    return (
        '<g fill="#fff1dd" font-weight="bold">'
        f'<text x="48" y="931" font-size="43" letter-spacing="-1" font-family="Arial, sans-serif">{active} active days</text>'
        f'<text x="948" y="914" font-size="23" text-anchor="end" letter-spacing=".8" font-family="monospace">{span}</text></g>'
    )


def slot(name, content):
    return f'<!--{name}-->{content}<!--/{name}-->'


def render(template, first, levels):
    mask, floor = tiles(first, levels)
    svg = template
    for name, content in (('mask', mask), ('floor', floor), ('score', footer(first, levels))):
        svg, count = re.subn(slot(name, '.*?'), slot(name, content), svg, flags=re.S)
        if count != 1:
            raise ValueError(f'Expected one {name} in the rally template')
    svg, count = re.subn('<title id="t">[^<]*</title>', f'<title id="t">{title(first, levels)}</title>', svg)
    if count != 1:
        raise ValueError('Missing title in the rally template')
    ET.fromstring(svg)
    return svg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--html', type=Path, help='Local contribution page for offline tests')
    args = parser.parse_args()
    if args.html:
        source = args.html.read_text()
    else:
        request = Request(CALENDAR_URL, headers={'User-Agent': 'YAMANOE-public-profile-rally'})
        with urlopen(request, timeout=30) as response:
            source = response.read().decode()
    first, levels = Calendar().read(source, datetime.now(timezone.utc).date())
    svg = render(TEMPLATE.read_text(), first, levels)
    args.output.write_text(svg)
    print(title(first, levels))


if __name__ == '__main__':
    main()
