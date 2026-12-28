// Render a single 31313 design per process. Keep source credits local to these drawings.
const fs = require('node:fs');
const path = require('node:path');
const {mesh, dest, author, url, jobs, details, credit, outline: site, draft} = JSON.parse(fs.readFileSync(0, 'utf8'));
process.env.EV3_CAD_SOURCE = mesh;
const {render} = require('../../renderer.cjs');
const seen = {}, plugs = {}, faults = [];

for (const [name, eye, parts, previous, size, page, arrows=[], zoom=0, marks=[], close=false, leads=0, tags=[]] of jobs) {
  const file = path.resolve(dest, name);
  fs.mkdirSync(path.dirname(file), {recursive:true});
  const fields = {
    Source: url + '#page=' + page,
    Description: 'Design by ' + author + '. Independent static reconstruction using LDraw.org parts.',
    Copyright: credit,
    License: 'LDraw parts only: https://library.ldraw.org/documentation/licenses-and-legal/legal-information'
  };
  const credits = () => Object.entries(fields).map(([k,v]) => Buffer.from(k+'\0'+v, 'latin1'));
  // Three numbers give the camera side, three more the direction that points up in the picture.
  const [view, up] = [eye.slice(0,3), eye.length > 3 ? eye.slice(3) : [0,-1,0]];
  const outline = site && /-\d+[a-z]?\.png$/.test(name);  // Not in the overviews.
  const visible = seen[name] = render(parts,view,size,file,2,up,previous,{credits,outline,arrows,zoom,marks,close,tags});
  // The last arrows belong to the plugs of cables. Another picture of the step may show those.
  if (leads || tags.length) {
    const plug = visible.arrows.slice(visible.arrows.length-leads);
    plugs[name] = [plug, visible.tags.filter((_,i) => tags[i][2] < 0 || plug[tags[i][2]] >= 60)];
  }
  const ring = 18*visible.scale*1200/size;  // Pixels in a picture of 1200.
  if (draft && marks.length && ring < 45) console.log(name + ' has rings of ' + Math.round(ring) + ' px');
  if (visible.arrows.slice(0,visible.arrows.length-leads).some(n => n < 150)) faults.push(name + ' hides an arrow: ' + visible.arrows);
  const hidden = visible.filter(n => n < 12).length;
  // Site models choose their own detail views.
  if ((hidden || details[name]) && !site) {
    console.log(name, hidden, 'small or hidden additions');
    // Keep the relative orientation and spacing of the new parts for inspection.
    const detail = name.replace('.png','-detail.png');
    render(details[name] || parts.slice(previous),view,size*.75,path.join(dest,detail),2,up,0,{credits});
  }
}
if (faults.length) console.error(faults.join('\n'));
if (faults.length && !draft) process.exit(1);
fs.writeFileSync(path.join(dest, 'visible.json'), JSON.stringify(seen));
fs.writeFileSync(path.join(dest, 'plugs.json'), JSON.stringify(plugs));
