process.env.EV3_CAD_SOURCE=process.cwd()+'/s-cad.json';
const {render}=require('../renderer.cjs');
for(const j of JSON.parse(require('fs').readFileSync('jobs.json')))render(j.parts,j.eye,j.size,j.file,2,[0,-1,0],j.previous,{outline:j.outline,arrows:j.arrows,credits:()=>[]});
