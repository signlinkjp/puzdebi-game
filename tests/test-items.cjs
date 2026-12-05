// No.008 regression: item activation clears every block in its scope, including
// other items; items outside the scope survive; nothing triggers twice; the
// item-origin BINGO score is the plain sum of the match frames.
// 4 item kinds x 49 positions x 10 random boards = 1960 cases.
const fs = require('fs'), vm = require('vm'), assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname + '/../Puzdebi/www/index.html', 'utf8');
const src = html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1];
const E = vm.runInNewContext(src + '\nEngine');
let state = 12345;
const rng = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 4294967296);
let cases = 0, scored = 0, simultaneous = 0, chain = 0;
for (const token of ['@bomb', '@rocket-v', '@rocket-h', '@cross']) for (let i = 0; i < 49; i++) for (let k = 0; k < 10; k++) {
  const b = E.initial(false, rng, 7);
  b[i] = token;
  const info = E.itemInfo(token, i);
  const scope = Array.from(E.itemCells(7, i, info.kind, info.vertical));
  const inside = scope.find(j => j !== i);
  const outside = b.findIndex((_, j) => !scope.includes(j));
  b[inside] = '@cross';
  b[outside] = '@bomb';
  const r = E.activate(b, i, false, rng, .55, false, true);
  assert.deepEqual(Array.from(r.frames[0].clear).sort((a, b) => a - b), scope.sort((a, b) => a - b));
  assert.equal(r.frames[0].after.filter(E.isItem).length, 1);
  assert.equal(r.frames[0].after.filter(x => x === '@bomb').length, 1);
  assert.equal(r.frames.filter(f => f.kind !== 'match').length, 1);
  const matches = r.frames.filter(f => f.kind === 'match');
  assert.equal(r.score, matches.reduce((sum, f) => sum + f.pts, 0));
  for (const f of matches) assert.equal(f.pts, 120 * f.lines * f.depth + 50 * Math.max(0, f.lines - 1));
  assert.equal(r.credit, Math.max(0, r.depth - 1));
  cases++;
  if (r.score > 0) scored++;
  if (matches.some(f => f.lines > 1)) simultaneous++;
  if (r.depth >= 2) chain++;
}
console.log(JSON.stringify({ cases, scored, simultaneous, chain, result: 'PASS' }));
