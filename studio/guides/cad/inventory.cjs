// Match the complete drawing set to the reader's steps and part trays offline.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const plan = require('./plates.json');
const parts = require('./step-parts.json');
const order = require('./order.json');
const trays = require('./trays.json');
const root = path.resolve(__dirname, '../lessons');

function compare(folder, expected) {
  const files = fs.readdirSync(path.join(root, folder)).filter(file => file.endsWith('.png'));
  assert.deepEqual(files.sort(), [...expected].sort(), folder);
  console.log(folder, expected.size, 'illustrations checked');
}

const expected = new Set();
for (const [id, list] of Object.entries(parts)) {
  const text = fs.readFileSync(path.join(root, '_' + id + '.qmd'), 'utf8').split('\n');
  const rows = text.filter(line => line.includes('data-step='));
  const captions = text.filter(line => line.startsWith('[['));
  const {ids, details} = plan[id];
  assert.equal(rows.length, ids.length);
  assert.equal(rows.length, list.length);
  assert.equal(rows.length, captions.length);
  for (const [i, row] of rows.entries()) {
    const step = i + 1;
    assert.match(row, /data-page="\d+"/);
    const key = id + '-' + step;
    expected.add(key + '.png');
    for (const piece of list[i].split(' ').filter(Boolean)) {
      expected.add(piece.split(':')[0] + '.png');
    }
    if (details[step]) {
      const [, ...groups] = details[step];
      for (let j = 1; j <= Math.max(1, groups.length); j++) expected.add(key + '-d' + j + '.png');
    }
  }
}
compare('cad', expected);

const steps = new Set(), extra = new Set();
const assemblies = {'triple-torque':[19,29,35], 'flipper-sumo':[7]};
for (const [id, joins] of Object.entries(assemblies)) {
  for (const [step] of order[id]) {
    steps.add(id + '-s' + step + '.png');
    const tray = trays[id][step];
    if (!tray) assert.ok(joins.includes(Number(step)), id + ' ' + step);
    else for (const item of tray.split(' ')) {
      const file = item.split(':')[0] + '.png';
      const coloured = file.includes('_');
      assert.ok(fs.existsSync(path.join(root, coloured ? 'cad-parts' : 'cad', file)), file);
      if (coloured) extra.add(file);
    }
  }
}
compare('cad-steps', steps);
compare('cad-parts', extra);
