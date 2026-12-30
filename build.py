#!/usr/bin/env python3
"""Builds index.html from template.html and posts.json. Run: python3 build.py"""
import hashlib, html, json, re
from itertools import groupby
from math import sin
from pathlib import Path

HERE = Path(__file__).parent
esc = html.escape
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
TOPICS = {'ai': 'AI agents', 'data': 'Data engineering', 'backend': 'Backend', 'field': 'Field notes', 'personal': 'Personal'}

def rows(items):
    o, i = [], 0
    for year, group in groupby(items, key=lambda p: p['date'][:4]):
        li = ''
        for p in group:
            (src, url), *also = p['links']
            extra = ''.join(f' and <a href="{esc(u)}">{esc(s)}</a>' for s, u in also)
            li += (f'<li class="{p["topic"]}" data-t="{p["topic"]}" data-i="{i}"><time datetime="{p["date"]}">{int(p["date"][8:])} {MONTHS[int(p["date"][5:7]) - 1]}</time>'
                   f'<div><a class="t" href="{esc(url)}">{esc(p["title"])}</a><small>{TOPICS[p["topic"]]}, on {esc(src)}{extra}</small></div></li>')
            i += 1
        o.append(f'<section class="year"><h3>{year}</h3><ul>{li}</ul></section>')
    return ''.join(o)

def beads(items):
    """One thread per topic, one bead per post, oldest on the left."""
    left, right, top, gap = 150, 1262, 34, 56
    step = (right - left) / (len(items) - 1)
    line = lambda row, x: top + row * gap + 9 * sin(x / 95 + row * 1.7)
    o = ['<svg class="beads" viewBox="0 0 1280 312" role="group" aria-label="Posts by topic, oldest to newest">']
    for r, (k, name) in enumerate(TOPICS.items()):
        pts = ' '.join(f'{x},{line(r, x):.1f}' for x in range(left - 14, right + 15, 6))
        o.append(f'<g class="{k}"><path d="M{pts.replace(" ", "L")}" style="stroke:var(--t)"/><text x="0" y="{line(r, left - 14) + 5:.0f}">{name}</text></g>')
    seen = None
    for n, (i, p) in enumerate(reversed(list(enumerate(items)))):
        x, year = left + n * step, p['date'][:4]
        if year != seen:
            seen = year
            if year != '2019':
                o.append(f'<text x="{x:.0f}" y="308" text-anchor="middle">{year}</text>')
        y = line(list(TOPICS).index(p['topic']), x)
        o.append(f'<a class="bead {p["topic"]}" data-i="{i}" href="{esc(p["links"][0][1])}" aria-label="{esc(p["title"])}, {year}"><circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="13"/><circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="5.5" style="fill:var(--t)"/></a>')
    return ''.join(o) + '</svg>'

def sketches():
    """Small thread drawings, one per strength. Each shows its idea, read left to right."""
    def draw(kind, colour, n, f, end=lambda i: 1):
        o = f'<svg class="sketch" viewBox="0 0 520 120" aria-hidden="true" style="stroke:var(--{colour})">'
        for i in range(n):
            last = int(65 * end(i))
            pts = 'L'.join(f'{4 + k * 8 - k / 65 * 8:.0f},{60 + f(i, k / 65):.1f}' for k in range(last + 1))
            o += f'<path d="M{pts}"/>'
            if kind != 'reach' or i % 3 == 0:
                x, y = 4 + last * 8 - last / 65 * 8, 60 + f(i, last / 65)
                o += f'<circle cx="{x:.0f}" cy="{y:.1f}" r="1.8" style="fill:var(--{colour})"/>'
        return o + '</svg>'
    ease = lambda t: t * t * (3 - 2 * t)
    return {
        # unpredictable lines settle into steady ones
        'SKETCH_STEADY': draw('steady', 'coral', 12, lambda i, t: (i - 5.5) * 5 + (1 - ease(min(1, t * 1.5))) * 34 * sin(i * 2.1 + t * (9 + i % 5 * 3))),
        # eighteen lines start, two are needed: one-ninth
        'SKETCH_FEWER': draw('fewer', 'coral', 18, lambda i, t: (i - 8.5) * 5.6 * (1 - .25 * t) + 4 * sin(i + t * 5), lambda i: 1 if i in (5, 12) else .18 + (i * 7 % 18) / 18 * .5),
        # scattered sources, one stream, tidy rows
        'SKETCH_ORDER': draw('order', 'sand', 14, lambda i, t: (sin(i * 5.3) * 54 * (1 - ease(min(1, t * 2.2))) + (i - 6.5) * (1 if t < .45 else 1 + 6.5 * ease((t - .45) / .55)))),
        # one idea reaches thirty organisations
        'SKETCH_REACH': draw('reach', 'blue', 30, lambda i, t: (i - 14.5) * 3.8 * ease(max(0, (t - .22) / .78)) + 5 * sin(t * 6) * (1 - t)),
    }

def features(items):
    """Posts with a "feature" in posts.json: the first is large, the rest are cards."""
    picks = sorted((p for p in items if 'feature' in p), key=lambda p: p['feature']['order'])
    o = []
    for n, p in enumerate(picks):
        f, (src, url) = p['feature'], p['links'][0]
        o.append(f'<a class="{"card" if n else "talk"}" href="{esc(url)}"><span class="shot"><img src="{esc(f["image"])}" loading="lazy" alt="{esc(f["alt"])}"></span>'
                 f'<span><span class="name">{esc(f["headline"])}</span><small>{esc(p["title"])}</small><span class="watch">Read on {esc(src)}</span></span></a>')
    return o[0] + '<div class="cards">' + ''.join(o[1:]) + '</div>'

if __name__ == '__main__':
    items = sorted(json.loads((HERE / 'posts.json').read_text()), key=lambda p: p['date'], reverse=True)
    page = (HERE / 'template.html').read_text()
    chips = '<button type="button" id="f-all" data-f="" aria-pressed="true">All</button>' + ''.join(
        f'<button type="button" id="f-{k}" data-f="{k}" aria-pressed="false">{v}</button>' for k, v in TOPICS.items())
    parts = {'POSTS': rows(items), 'CHIPS': chips, 'COUNT': str(len(items)), 'BEADS': beads(items), 'FEATURES': features(items),
             'LATEST': f'<a href="{esc(items[0]["links"][0][1])}">{esc(items[0]["title"])}</a>'}
    parts |= sketches()
    for key, val in parts.items():
        assert '{{' + key + '}}' in page, key
        page = page.replace('{{' + key + '}}', val)
    # Stamp css and js with their content, so browsers fetch a new copy after every change
    stamp = lambda m: f'{m[1]}?v={hashlib.md5((HERE / m[1]).read_bytes()).hexdigest()[:8]}"'
    page = re.sub(r'(assets/[\w-]+\.(?:css|js))"', stamp, page)
    (HERE / 'index.html').write_text(page)
    print(f'index.html built with {len(items)} posts')
