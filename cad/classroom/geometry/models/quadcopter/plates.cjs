// Use the same palette, shape marks and PNG credit blocks as the web lessons.
const fs = require('node:fs');
const {render} = require('../../../../../tools/hole-marks/renderer.cjs');
const {texts} = require('../../../../../studio/guides/cad/credits.cjs');
for(const job of JSON.parse(fs.readFileSync(0,'utf8'))){
  const {parts,file,eye,old,arrows,rings} = job;
  const visible = render(parts,eye,1250,file,2,job.up || [0,-1,0],old,
      {credits:texts, seams:true,outline:'all',arrows,rings,over:false});
  if(visible.arrows.slice(0,arrows.length).some(n=>n<15))
    console.info(file,'check arrow areas',visible.arrows.slice(0,arrows.length));
}
