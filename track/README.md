# Track record

Each weekly refresh saves the app's predictions for the coming week (`week-N.json`, from `snapshot.js`), and
the next refresh grades them against the results (`grade.py`, writing `record.json`): for each market, how often
picks the app rated, say, 80-90% actually landed. Game markets are graded from the final scores; player legs from
the weekly logs, so a leg is only graded when that player's game is logged.

Anytime TDs: a player missing from that week's logs counts as no TD, so that record is a little rough.
