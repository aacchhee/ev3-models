// The drawings of one guide from ownguide.py, in one process.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
process.env.EV3_CAD_SOURCE = process.argv[2];
const library = require(process.argv[2]);
const {render, shape, rot, add} = require('../../renderer.cjs');
const [meta, jobs] = JSON.parse(fs.readFileSync(0, 'utf8'));
require('../../credits.cjs').texts = () =>
  Object.entries(meta).map(([key, value]) => Buffer.from(key + '\0' + value, 'latin1'));
const WIDE = 960, TALL = 1200;
const trial = path.join(os.tmpdir(), `ownplates-${process.pid}.png`);
const hidden = [];
for (const [name, eye, rows, old, arrows, {flip = false, zoom = 0, up = [0, flip ? 1 : -1, 0], wrong}] of jobs) {
  const file = path.join(process.argv[3], name), step = name.startsWith('steps/');
  // Right and wrong get one frame: each holds the corners of the other's bright parts, as triangles without an area.
  const framed = (own, other) => {
    const id = `frame-${name}-${own === rows ? 'right' : 'wrong'}`;
    library[id + '.dat'] = other.slice(old).flatMap(([part, colour, at, turn]) => shape(part, colour).flatMap(face =>
      face.slice(1).map(corner => add(rot(turn, corner), at).join(' ')).map(corner => `3 16 ${corner} ${corner} ${corner}`)));
    return [...own, [id, 16, [0, 0, 0], [1, 0, 0, 0, 1, 0, 0, 0, 1]]];
  };
  const main = wrong ? framed(rows, wrong) : rows;
  const draw = (size, target, ss, lines) => render(main, eye, size, target, ss, up, old, {outline: step, arrows: lines, zoom});
  // The renderer sets the longer side. A small trial tells the size for a full width.
  draw(200, trial, 1, arrows);
  const head = fs.readFileSync(trial), w = head.readUInt32BE(16), h = head.readUInt32BE(20);
  const size = Math.round(Math.min(WIDE * Math.max(1, h / w), h > w ? TALL : WIDE));
  let visible = draw(size, file, 2, arrows);
  // The head must show the hole that the part goes into.
  const seen = (_, i) => visible.arrows[i] >= 150 && visible.heads[i] >= 60;
  const good = arrows.filter(seen);
  if (good.length < arrows.length) {
    const twin = arrow => good.some(other => arrow.flat().every((v, i) =>
      Math.abs(other.flat()[i] - (i % 3 ? v : -v)) < 1));
    // A second drawing keeps only the arrows that show there. So does the far side of a mirrored pair.
    if (!name.includes('detail')) arrows.forEach((arrow, i) => {
      if (!seen(arrow, i) && !twin(arrow)) hidden.push(`${name} hides arrow ${i + 1} to ${arrow.at(-1).map(Math.round)}: ${visible.arrows[i]} px, head ${visible.heads[i]}`);
    });
    visible = draw(size, file, 2, good);
  }
  if (wrong) render(framed(wrong, rows), eye, size, file + '.wrong.png', 2, up, old, {outline: step, arrows, zoom});  // ownguide.py puts it beside the right one.
  const small = visible.flatMap((area, i) => area < 80 && old + i < rows.length ? [`${i + 1} (${rows[old + i][0]})`] : []);
  if (small.length && step) console.log(name, 'check visibility of additions', small.join(', '));
}
fs.rmSync(trial, {force: true});
if (hidden.length) console.log('LOOK ' + hidden.join('\nLOOK '));
