# Track record

Each weekly refresh saves the app's predictions for the coming week (`week-N.json`, from `snapshot.js`), and
the next refresh grades them against the results (`grade.py`, writing `record.json`): for each market, how often
picks the app rated, say, 80-90% actually landed. Game markets are graded from the final scores; player legs from
the weekly logs, so a leg is only graded when that player's game is logged.

Anytime TDs: a player missing from that week's logs counts as no TD, so that record is a little rough.

## Back-tests (`backtest/`)

`backtest/week-11.json` to `week-14.json` are today's model (as of 17 Dec 2026, before the spread change) re-run on
each week's data exactly as the page had it before kickoff, so they can be graded like real picks
(`cp track/grade.py track/backtest/ && python3 track/backtest/grade.py index.html`). Week 12 has no player logs, so its
TD and player legs can't be graded. They're kept apart from the real weekly snapshots so the real record stays honest.

Weeks 11-14 back-test: spread 22/56 covered (39%) v about 54% said; over/under 63% v 57%; to win 70% v 68%;
anytime TD 27% v 27% (weeks 11, 13, 14); bet builder legs 74% v 74%; trios 41% v 41% (22 trios).

`spread_test.py` compares simple spread methods on every Thursday page from Week 11 on, so it grows each week (run from the repo root). None beat a coin flip
reliably: point differential 41%, only big gaps 52% (23 picks), underdogs 48%, favourites 52%; home sides 62% is
very likely noise. So the app now shrinks spread chances to within a few points of 50% (`SPREAD_K`) and leaves spreads
out of the Top 5 until the real record shows an edge.
