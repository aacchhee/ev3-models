// One process per static model. Use its own credits for every drawing.
const fs = require('node:fs');
const path = require('node:path');
process.env.EV3_CAD_SOURCE = process.argv[2];
const {render, diff} = require('../../renderer.cjs');
const [meta, jobs] = JSON.parse(fs.readFileSync(0, 'utf8'));
require('../../credits.cjs').texts = () =>
  Object.entries(meta).map(([key, value]) => Buffer.from(key + '\0' + value, 'latin1'));
// A drawing annotation only. The arrow runs along its local X axis and faces the camera.
function arrow(eye, [from, to]) {
  const [x, y, z] = diff(to, from);
  const [a, b, c] = eye;
  const side = [y*c-z*b, z*a-x*c, x*b-y*a];
  const length = Math.hypot(...side);
  if (length < 1e-6) throw Error('Insertion direction hidden by camera');
  const [u, v, w] = side.map(t => 6*t/length);
  return ['guide-arrow', 2, from, [x,u,0, y,v,0, z,w,0]];
}
if (jobs.some(job => job[5]?.length)) {
  require(process.env.EV3_CAD_SOURCE)['guide-arrow.dat'] = [
    '4 16 0 -.32 0 .68 -.32 0 .68 .32 0 0 .32 0',
    '3 16 .68 -1 0 1 0 0 .68 1 0',
  ];
}
for (const [name, eye, rows, old, size, arrows = []] of jobs) {
  const file = path.join(process.argv[3], name);
  for (const line of arrows) rows.push(arrow(eye, line));
  const visible = render(rows, eye, size, file, 2, [0, -1, 0], old);
  const small = visible.flatMap((area, i) => area < 80 ? [i + 1] : []);
  if (small.length) console.log(name, 'check visibility of additions', small.join(', '));
}
