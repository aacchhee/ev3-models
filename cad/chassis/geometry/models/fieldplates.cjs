// One process per static model. Use its own credits for every drawing.
const fs = require('node:fs');
const path = require('node:path');
process.env.EV3_CAD_SOURCE = process.argv[2];
const {render} = require('../../renderer.cjs');
// Guides opt in to a thin contour around light parts added in each step.
const [meta, jobs, outline = false] = JSON.parse(fs.readFileSync(0, 'utf8'));
require('../../credits.cjs').texts = () =>
  Object.entries(meta).map(([key, value]) => Buffer.from(key + '\0' + value, 'latin1'));
const faults = [];
for (const [name, eye, rows, old, size, arrows = [], {zoom = 0, width = 0} = {}] of jobs) {
  const file = path.join(process.argv[3], name);
  const draw = pixels => render(rows, eye, pixels, file, 2, [0, -1, 0], old, {outline: outline && old > 0, arrows, zoom});
  let visible = draw(size);
  // A tall picture gets more pixels until it is wide enough.
  const wide = fs.readFileSync(file).readUInt32BE(16);
  if (wide < width) visible = draw(Math.ceil((size - 12) * (width - 12) / (wide - 13)) + 12);
  const hidden = visible.arrows.flatMap((n, i) => n < 150 || visible.heads[i] < 60 ? [`${i + 1} (${n}, head ${visible.heads[i]})`] : []);
  if (hidden.length) faults.push(name + ' hides arrow ' + hidden.join(', '));
  const small = visible.flatMap((area, i) => area < 80 ? [i + 1] : []);
  if (small.length) console.log(name, 'check visibility of additions', small.join(', '));
}
if (faults.length) throw Error(faults.join('\n'));
