// Use the same palette, shape marks and PNG credit blocks as the web lessons.
const fs = require('node:fs');
const {render} = require('../../../../../tools/hole-marks/renderer.cjs');
const {texts} = require('../../../../../studio/guides/cad/credits.cjs');
// The renderer frames parts and arrows only. A zero-length arrow draws nothing, so
// eight of them round a hole keep its whole green ring inside the picture.
const frame = ([centre,normal,cross]) => cross ? [] : [...Array(8).keys()].map(i => {
  const k = normal.findIndex(x => Math.abs(x) > .5), point = [...centre];
  point[(k+1)%3] += 7*Math.cos(i*Math.PI/4);
  point[(k+2)%3] += 7*Math.sin(i*Math.PI/4);
  return [point,point];
});
for(const job of JSON.parse(fs.readFileSync(0,'utf8'))){
  const {parts,file,eye,old,arrows,rings} = job;
  const visible = render(parts,eye,1250,file,2,job.up || [0,-1,0],old,
      {credits:texts, seams:true,outline:'all',arrows:[...arrows,...rings.flatMap(frame)],rings,over:false});
  if(visible.arrows.slice(0,arrows.length).some(n=>n<15))
    console.info(file,'check arrow areas',visible.arrows.slice(0,arrows.length));
}
