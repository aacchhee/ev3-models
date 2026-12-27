// Rate camera directions for each step: how well do the new parts and their arrows show?
// stdin: [[rows, previous, arrows, below], ...]   stdout per job: [[eye, score, least share of a part, least share of an arrow], ...]
// A share compares the visible area with the best view of that part. views.py picks one view per step from these.
// Usage: EV3_CAD_SOURCE=cad.json node views.cjs < jobs.json
const {render}=require('../renderer.cjs');
const SIZE=260;
const eyeOf=(degrees,y)=>[Math.cos(degrees*Math.PI/180),y,Math.sin(degrees*Math.PI/180)].map(v=>Math.round(v*100)/100);
for(const [rows,previous,arrows,below] of JSON.parse(require('fs').readFileSync(0,'utf8'))){
  const seen=new Map();
  const look=(d,y)=>{
    d=(d+360)%360;
    const key=d+' '+y;
    if(!seen.has(key)){
      const areas=render(rows,eyeOf(d,y),SIZE,null,1,[0,-1,0],previous,{outline:'all',arrows,over:false});
      const eye=eyeOf(d,y),far=Math.hypot(...eye);
      // The hole or pin that a part goes to can be seen when its arrow points away from the camera.
      const seats=arrows.map(([from,to])=>{
        const way=to.map((n,i)=>n-from[i]);
        return Math.max(0,Math.min(1,.2-1.8*way.reduce((sum,n,i)=>sum+n*eye[i],0)/far/Math.hypot(...way)));
      });
      seen.set(key,{d,y,eye,seats,parts:[...areas],arrows:areas.arrows});
    }
  };
  const low=below?.6:-.55;
  for(let d=15;d<360;d+=30)look(d,low);
  const rank=()=>{
    const all=[...seen.values()],best=kind=>all[0][kind].map((_,i)=>Math.max(1,...all.map(v=>v[kind][i])));
    const top={parts:best('parts'),arrows:best('arrows')};
    for(const v of all){
      const share=kind=>v[kind].map((n,i)=>top[kind][i]<6?1:n/top[kind][i]);
      v.shares={parts:share('parts'),arrows:share('arrows')};
      const mean=a=>a.length?a.reduce((x,y)=>x+y)/a.length:1,least=a=>Math.min(1,...a);
      v.score=mean(v.shares.parts)+least(v.shares.parts.map(x=>Math.min(1,x*2)))+1.5*mean(v.seats)+mean(v.shares.arrows)+1.8*least(v.shares.arrows.map(x=>Math.min(1,x*2)))
        -(Math.abs(v.y)>.8?.2:0)-(v.d%90===0?1.1:v.d%90===15||v.d%90===75?.15:0);  // Straight from a side a robot looks flat.
    }
    return all.sort((a,b)=>b.score-a.score);
  };
  for(const {d} of rank().slice(0,2))for(const y of below?[.35,.95]:[-.35,-.85])look(d,y);
  for(const {d,y} of rank().slice(0,2)){look(d-15,y);look(d+15,y)}
  const round=n=>Math.round(n*100)/100;
  console.log(JSON.stringify(rank().map(({eye,score,shares})=>[eye,round(score),round(Math.min(1,...shares.parts)),round(Math.min(1,...shares.arrows))])));
}
