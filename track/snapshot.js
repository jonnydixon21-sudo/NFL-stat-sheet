// Save this week's predictions from the built page: node track/snapshot.js index.html track/week-14.json
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.route(/^https?:/, r => r.abort());
  await p.goto('file://' + path.resolve(src)); await p.waitForTimeout(800);
  const x = await p.evaluate(() => window.__predictions());
  x.saved = new Date().toISOString();
  // a later run in the same week (e.g. Sunday's news update) replaces the picks for games still to play
  // but keeps the earlier picks for games already played (e.g. Thursday night), so those still get graded
  if (fs.existsSync(out)) {
    const old = JSON.parse(fs.readFileSync(out, 'utf8'));
    if (old.week === x.week) {
      const live = new Set(x.games.map(g => g.a + g.h)), teams = new Set(x.games.flatMap(g => [g.a, g.h]));
      x.games = old.games.filter(g => !live.has(g.a + g.h)).concat(x.games);
      x.bb = old.bb.filter(g => !live.has(g.a + g.h)).concat(x.bb);
      x.players = old.players.filter(p => !teams.has(p.t)).concat(x.players);
    }
  }
  fs.writeFileSync(out, JSON.stringify(x, null, 1));
  console.log(`saved ${out}: ${x.games.length} games, ${x.players.length} players, ${x.bb.length} bet builders`);
  await b.close();
})();
