// Draw the pictures of one of our own guides: pale parts first, then the new ones in full colour with their arrows.
const fs = require('node:fs');
const path = require('node:path');
process.env.EV3_CAD_SOURCE = process.argv[2];
const {render} = require('../../renderer.cjs');
const WIDE = 1000, NARROW = 920;
const [credit, jobs] = JSON.parse(fs.readFileSync(0, 'utf8'));
const credits = () => Object.entries(credit).map(([key, value]) => Buffer.from(key + '\0' + value, 'latin1'));
for (const [name, eye, rows, pale, arrows, zoom, up, fresh] of jobs) {
  const file = path.join(process.argv[3], name);
  const options = {outline: name.startsWith('steps/'), arrows, zoom, credits};
  const draw = size => render(rows, eye, size, file, 2, up, pale, options);
  let seen = draw(WIDE);
  // A tall picture gets the same width as the others.
  const header = Buffer.alloc(24), handle = fs.openSync(file);
  fs.readSync(handle, header, 0, 24, 0);
  fs.closeSync(handle);
  const [w, h] = [header.readUInt32BE(16), header.readUInt32BE(20)];
  if (w < NARROW) seen = draw(Math.ceil((NARROW - 12) * (h - 12) / (w - 12)) + 14);
  const list = (areas, least) => areas.flatMap((area, i) => area < least ? [i + 1] : []);
  const hidden = list(seen.heads, 60), small = list(seen.slice(seen.length - fresh), 80);
  if (hidden.length) console.log(name, 'hides the head of arrow', hidden.join(', '), 'of', arrows.length);
  if (small.length) console.log(name, 'hardly shows new part', small.join(', '), 'of', fresh);
}
