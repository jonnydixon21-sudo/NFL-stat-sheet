"""Grade saved predictions against what happened and keep a running track record.
Usage: python3 track/grade.py index.html   (grades every track/week-N.json whose week has results in the page,
writes track/record.json and prints a summary). Scores come from the page's results (R); player legs are
graded from the page's weekly logs (D.players[].lg), so a leg is only graded when that player's week is logged."""
import json, sys, glob, os
here = os.path.dirname(os.path.abspath(__file__))
html = open(sys.argv[1]).read().split('\n')
dec = json.JSONDecoder()
def grab(name):
    for l in html:
        if l.startswith(f'const {name} = '): return dec.raw_decode(l[len(f'const {name} = '):])[0]
D, R = grab('D'), grab('R')
res = {(r[0], r[1], r[3]): r for r in R}
PL = {p['n']: p for p in D['players']}
BUCKETS = [(.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1.01)]
TDB = [(0, .2), (.2, .35), (.35, .5), (.5, .65), (.65, 1.01)]
rec = {}  # market -> list of (p, hit)
def add(m, p, hit):
    if hit is not None: rec.setdefault(m, []).append((p, 1 if hit else 0))
def leg_hit(l, w, g, r):
    if l['k'] == 'win':
        hp, ap = r[4], r[2]; win = r[3] if hp > ap else r[1] if ap > hp else None
        return None if win is None else win == l['t']
    if l['k'] == 'tot':
        tot = float(l['bet'].split()[1]); pts = r[2] + r[4]
        return None if pts == tot else (pts > tot) == l['over']
    p = PL.get(l['who']); e = p and p.get('lg', {}).get(str(w))
    if not isinstance(e, dict): return None
    v = {'py': e.get('py'), 'ptd': e.get('ptd'), 'ry': e.get('ry'), 'ny': e.get('ny'), 'rec': e.get('rec'),
         'td': (e.get('rtd') or 0) + (e.get('ntd') or 0)}[l['k']]
    return None if v is None else v >= l['line']
weeks = []
for f in sorted(glob.glob(os.path.join(here, 'week-*.json'))):
    x = json.load(open(f)); w = x['week']; graded = 0
    for g in x['games']:
        r = res.get((w, g['a'], g['h']))
        if not r: continue
        graded += 1; margin = r[4] - r[2]; pts = r[2] + r[4]
        homeLine = -g['sp'] if g['fav'] == g['h'] else g['sp']
        cov = margin + homeLine
        ph = g['pHomeCover']; side = ph >= .5
        if cov != 0: add('spread', max(ph, 1 - ph), (cov > 0) == side)
        po = g['pOver']
        if pts != g['tot']: add('total', max(po, 1 - po), (pts > g['tot']) == (po >= .5))
        pw = g['pHomeWin']
        if margin != 0: add('win', max(pw, 1 - pw), (margin > 0) == (pw >= .5))
    for p in x['players']:
        e = PL.get(p['n'], {}).get('lg', {}).get(str(w))
        played = any(k[0] == w and p['t'] in (k[1], k[2]) for k in res)
        if p['td'] is None or not played or e == 'bye': continue
        # a player missing from that week's logs (only the top ~40-50 at each position are logged) is counted as no TD,
        # which is right far more often than not but makes the TD record a little rough
        add('td', p['td'], isinstance(e, dict) and (e.get('rtd') or 0) + (e.get('ntd') or 0) > 0)
    for b in x['bb']:
        r = res.get((w, b['a'], b['h']))
        if not r: continue
        hits = [leg_hit(l, w, b, r) for l in b['legs']]
        for l, h in zip(b['legs'], hits): add('bb leg', l['p'], h)
        if b['legs'] and all(h is not None for h in hits): add('bb all 3', b['all'], all(hits))
    if graded: weeks.append(w)
def summary(m, rows):
    n = len(rows); exp = sum(p for p, _ in rows); hit = sum(h for _, h in rows)
    brier = sum((p - h) ** 2 for p, h in rows) / n
    bk = TDB if m == 'td' else BUCKETS
    buckets = []
    for lo, hi in bk:
        s = [(p, h) for p, h in rows if lo <= p < hi]
        if s: buckets.append({'range': f'{round(lo*100)}-{min(round(hi*100), 100)}%', 'n': len(s),
                              'predicted': round(sum(p for p, _ in s) / len(s), 3), 'actual': round(sum(h for _, h in s) / len(s), 3)})
    return {'n': n, 'predicted': round(exp / n, 3), 'actual': round(hit / n, 3), 'brier': round(brier, 3), 'buckets': buckets}
out = {'weeks': weeks, 'markets': {m: summary(m, rows) for m, rows in rec.items()}}
json.dump(out, open(os.path.join(here, 'record.json'), 'w'), indent=1)
print('Graded weeks:', weeks or 'none yet')
for m, s in out['markets'].items():
    print(f"{m:9} n={s['n']:4}  said {s['predicted']*100:4.0f}%  landed {s['actual']*100:4.0f}%  brier {s['brier']}")
    for b in s['buckets']: print(f"           {b['range']:>8}: n={b['n']:3}  said {b['predicted']*100:4.0f}%  landed {b['actual']*100:4.0f}%")
