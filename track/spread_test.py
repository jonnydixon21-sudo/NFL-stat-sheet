# Compare simple spread methods on every Thursday page from Week 11 on, graded against the results in index.html.
# Run from the repo root: python3 track/spread_test.py
import json, subprocess, math, statistics as st
dec = json.JSONDecoder()
def grab(L, k):
    for l in L:
        if l.startswith(f'const {k} = '): return dec.raw_decode(l[len(f'const {k} = '):])[0]
cur = open('index.html').read().split('\n'); Rall = grab(cur, 'R')
res = {(r[0], r[1], r[3]): r for r in Rall}
rows = []
# every Thursday page from Week 11 on: the "Weekly refresh: Week N" commits (Week 14 also has its Sunday news update)
log = subprocess.run(['git', 'log', '--format=%h %s'], capture_output=True, text=True).stdout.split('\n')
pages = sorted({(int(l.split('Week ')[1].split()[0].rstrip(':')), l.split()[0]) for l in log if 'Weekly refresh: Week ' in l})
for w, h in pages:
    if w < 11: continue
    L = subprocess.run(['git', 'show', f'{h}:index.html'], capture_output=True, text=True).stdout.split('\n')
    D = grab(L, 'D'); T = {t['ab']: t for t in D['teams']}
    lg = sum(t['pf'] for t in T.values()) / sum(t['gp'] for t in T.values())
    for g in D['games']:
        r = res.get((w, g['a'], g['h'])); o = g.get('odds')
        if not r or not o: continue
        A, H = T[g['a']], T[g['h']]
        mLine = o['sp'] if o['fav'] == g['h'] else -o['sp']
        pa = A['pf']/A['gp'] * H['pa']/H['gp'] / lg - .75; ph = H['pf']/H['gp'] * A['pa']/A['gp'] / lg + .75
        diff = (H['pf']-H['pa'])/H['gp'] - (A['pf']-A['pa'])/A['gp']   # point-differential gap
        margin = r[4] - r[2]; cov = margin - mLine
        if cov == 0: continue
        rows.append(dict(src=h, w=w, a=g['a'], h=g['h'], mLine=mLine, stat=(ph-pa), diff=diff, cov=cov, homefav=o['fav']==g['h']))
def score(name, side):  # side(row) -> +1 home, -1 away, 0 pass
    picks = [(side(x), x) for x in rows]; picks = [(s, x) for s, x in picks if s]
    hit = sum((s > 0) == (x['cov'] > 0) for s, x in picks)
    print(f'{name:42s} {hit}/{len(picks)} = {hit/max(len(picks),1):.0%}')
sg = lambda v: 1 if v > 0 else -1 if v < 0 else 0
score('current: stats margin v line', lambda x: sg(x['stat'] - x['mLine']))
score('point differential v line', lambda x: sg(x['diff'] - x['mLine']))
score('stats margin v line, only gaps 3+ pts', lambda x: sg(x['stat'] - x['mLine']) if abs((x['stat']-x['mLine'])/2) >= 1.5 else 0)
score('always underdog', lambda x: -1 if x['mLine'] > 0 else 1 if x['mLine'] < 0 else 0)
score('always home', lambda x: 1)
score('always favourite', lambda x: 1 if x['mLine'] > 0 else -1 if x['mLine'] < 0 else 0)
print('mean |cover margin|', st.mean(abs(x['cov']) for x in rows), 'sd', st.pstdev(x['cov'] for x in rows), 'n', len(rows), 'weeks', sorted({x['w'] for x in rows}))
