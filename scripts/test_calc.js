const fs = require('fs'), path = require('path');
const AG = require(path.join(__dirname, '..', 'assets', 'js', 'age.js'));
const out = [];
for (const by of [1930, 1955, 1984, 1999, 2000, 2012, 2026]) for (const [bm, bd] of [[1, 1], [2, 29], [6, 15], [12, 31]]) for (const [y, m, d] of [[2026, 1, 1], [2026, 6, 15], [2026, 10, 21], [2026, 12, 31], [2030, 2, 28]]) {
  if (y < by) continue;
  out.push([by, bm, bd, y, m, d, AG.manAge(by, bm, bd, y, m, d), AG.ganji(by) + AG.colorZodiac(by)]);
}
fs.writeFileSync(path.join(__dirname, '_calc_js.json'), JSON.stringify(out));
console.log('cases', out.length);
