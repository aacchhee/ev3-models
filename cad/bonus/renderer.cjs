// Orthographic software renderer for static LDraw teaching plates.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib');
const source=require(process.env.EV3_CAD_SOURCE || '../../build/cad.json');
const palette={0:'303c49',1:'1662c8',2:'00a06c',4:'d32222',7:'a2a6af',14:'ffc929',15:'edf1f4',16:'adb5bd',19:'cab680',25:'fc9637',28:'897d62',47:'dee8ee',71:'abb3bd',72:'69737e',80:'999fa5',135:'a5acb6',179:'adb4bc',256:'252c34',32:'19272d',324:'d95930',494:'c4c5c6',334:'cba254',10:'99c9b7',8:'535866',151:'d8dce2'};
const identity=[1,0,0,0,1,0,0,0,1];
function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const diff=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
function unit(v){const l=Math.sqrt(dot(v,v))||1;return v.map(n=>n/l)}
function rot(m,[x,y,z]){return [m[0]*x+m[1]*y+m[2]*z,m[3]*x+m[4]*y+m[5]*z,m[6]*x+m[7]*y+m[8]*z]}
function mul(a,b){return a.map((_,i)=>{const r=i-i%3,c=i%3;return a[r]*b[c]+a[r+1]*b[c+3]+a[r+2]*b[c+6]})}
const parsed={},cache={};
function shape(name,col) {
  const key=name+'-'+col;
  if(cache[key])return cache[key];
  const faces=[];
  function walk(filename,color,mat,pos){
    if(!source[filename])throw Error(filename);
    const list=parsed[filename]??=source[filename].map(line=>{
      const args=line.trim().split(/\s+/);
      const ref=args[0]==='1'?args.pop().replaceAll('\\','/').toLowerCase():null;
      return [ref,...args.map(Number)];
    });
    for (const [ref,type,ink,...v] of list) {
      // A clear LCD cover would hide the display in this opaque renderer.
      const c=ref==='99148p01.dat' && ink===47 ? 72 : ink===16||ink===24 ? color : ink;
      const point=index=>add(pos,rot(mat,v.slice(index,index+3)));
      if(type===1) walk(ref,c,mul(mat,v.slice(3)),point(0));
      if(type===3||type===4) {
        const a=point(0),b=point(3),d=point(6);
        faces.push([c,a,b,d]);
        if(type===4)faces.push([c,a,d,point(9)]);
      }
    }
  }
  walk(name+'.dat',col,identity,[0,0,0]);
  return cache[key]=faces;
}
const colors={};
function rgb(c){return colors[c]??=(palette[c]||'b4bbc7').match(/../g).map(n=>parseInt(n,16))}
function int(n){const b=Buffer.alloc(4);b.writeUInt32BE(n);return b}
function chunk(name,bytes=Buffer.alloc(0)){
 const buf=Buffer.concat([Buffer.from(name),bytes]);
 return Buffer.concat([int(bytes.length),buf,int(z.crc32(buf))]);
}
// White and light grey additions are hard to tell from the pale parts already in place.
// Only these get a thin dark contour. Other new parts stand out by their colour.
const light=new Set([7,15,47,71,80,135,151,179,494]);
const contour=[0x2b,0x36,0x3f];
function contourMask(owners,marks,W,H,reach) {
  const fresh=new Uint8Array(W*H),wide=new Uint8Array(W*H),mask=new Uint8Array(W*H);
  for(let i=0;i<fresh.length;i++)fresh[i]=marks[owners[i]]?1:0;
  // Two passes of a running count keep this linear in the picture size.
  function spread(from,to,step,line,starts){
    for(const s of starts){
      let sum=0;
      for(let i=0;i<reach&&i<line;i++)sum+=from[s+i*step];
      for(let i=0;i<line;i++){
        if(i+reach<line)sum+=from[s+(i+reach)*step];
        to[s+i*step]=sum?1:0;
        if(i>=reach)sum-=from[s+(i-reach)*step];
      }
    }
  }
  spread(fresh,wide,1,W,Array.from({length:H},(_,y)=>y*W));
  spread(wide,mask,W,H,Array.from({length:W},(_,x)=>x));
  for(let i=0;i<mask.length;i++)if(fresh[i])mask[i]=0;
  return mask;
}
// An insertion arrow is a thin shaft with a cone. It takes part in the depth test,
// so it disappears behind parts and shows again where it leaves a hole.
const arrowInk=[0x00,0xb3,0x68];
const far=(a,b)=>Math.sqrt(dot(diff(b,a),diff(b,a)));
function arrow(points,radius){
  const tip=points.at(-1),path=points.slice(0,-1),sides=14,shaft=[],cone=[];
  const head=Math.min(radius*7,points.slice(1).reduce((sum,p,i)=>sum+far(points[i],p),0)*.6);
  while(path.length>1&&far(path.at(-1),tip)<head)path.pop();
  path.push(tip.map((n,k)=>n-unit(diff(tip,path.at(-1)))[k]*head));
  for(let part=1;part<path.length;part++){
    const [from,to]=path.slice(part-1),axis=unit(diff(to,from));
    const u=unit(cross(axis,Math.abs(axis[1])<.9?[0,1,0]:[1,0,0])),v=cross(axis,u);
    const at=(end,r,i)=>end.map((n,k)=>n+r*(u[k]*Math.cos(2*Math.PI*i/sides)+v[k]*Math.sin(2*Math.PI*i/sides)));
    for(let i=0;i<sides;i++){
      const [a,b,c,d]=[at(from,radius,i),at(from,radius,i+1),at(to,radius,i),at(to,radius,i+1)];
      shaft.push(['arrow',a,b,d],['arrow',a,d,c]);
      if(part<path.length-1)continue;
      const [e,f]=[at(to,radius*2.9,i),at(to,radius*2.9,i+1)];
      cone.push(['arrow',c,d,f],['arrow',c,f,e],['arrow',e,f,tip]);
    }
  }
  return [shaft,cone];
}
// A mark on a hole that takes a part: a ring on a round hole, a cross on an axle socket. Same shapes as
// tools/hole-marks/renderer.cjs. [mouth centre, outward normal, outline of a cross or nothing]
function mark([centre,normal,outline],inner=7.4,outer=10){
  if(outline){
    const middle=centre.map((c,k)=>c+.8*normal[k]);
    return outline.map((point,i)=>['arrow',middle,point,outline[(i+1)%outline.length]]);
  }
  const n=unit(normal),u=unit(cross(n,Math.abs(n[1])<.9?[0,1,0]:[1,0,0])),v=cross(n,u),sides=36,faces=[];
  const at=(r,i)=>centre.map((c,k)=>c+n[k]*.8+r*(u[k]*Math.cos(2*Math.PI*i/sides)+v[k]*Math.sin(2*Math.PI*i/sides)));
  for(let i=0;i<sides;i++){
    const [a,b,c,d]=[at(inner,i),at(inner,i+1),at(outer,i),at(outer,i+1)];
    faces.push(['arrow',a,b,d],['arrow',a,d,c]);
  }
  return faces;
}
// More than two points draw a smooth line through all of them, such as the way of a cable.
function curve(points){
  if(points.length<3)return points;
  const line=[points[0]],at=i=>points[Math.max(0,Math.min(points.length-1,i))];
  for(let i=1;i<points.length;i++)for(let n=1;n<=12;n++){
    const [a,b,c,d]=[at(i-2),at(i-1),at(i),at(i+1)],t=n/12;
    line.push(b.map((p,k)=>p+t/2*(c[k]-a[k]+t*(2*a[k]-5*p+4*c[k]-d[k]+t*(3*(p-c[k])+d[k]-a[k])))));
  }
  return line;
}
function render(parts,eye,size,file,ss=2,up=[0,-1,0],previous=0,options={}){
  // The field guides pass the outline flag on its own. Arrows are lists of points in model units.
  const {seams=false,outline=options===true,credits=require('./credits.cjs').texts}=options;
  const arrows=(options.arrows||[]).map(curve);
  const f=unit(eye),r=unit(cross(up,f)),d=cross(r,f);
  // LDraw has positive Y down. Right-handed view.
  const camera=[...r,...d,...f];

  let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
  // options.zoom frames the additions and arrows with this many model units around them.
  // Four numbers are the space on the left, on the right, above and below, where one side would stay empty.
  // options.close leaves out the additions, for a large part of which only the joints matter.
  const near=[Infinity,-Infinity,Infinity,-Infinity];
  const widen=(x,y)=>[x,-x,y,-y].forEach((v,i)=>{near[i]=i%2?Math.max(near[i],-v):Math.min(near[i],v)});
  const instances=parts.map(([id,col,pos=[0,0,0],mat=identity],index)=>{
    const faces=shape(id,col),m=mul(camera,mat),t=rot(camera,pos);
    for(const F of faces) for(let i=1;i<=3;i++){
      const [x,y]=add(rot(m,F[i]),t);
      if(x<xmin)xmin=x;if(x>xmax)xmax=x;
      if(y<ymin)ymin=y;if(y>ymax)ymax=y;
      if(options.zoom&&!options.close&&index>=previous)widen(x,y);
    }
    return {faces,m,t};
  });
  for(const point of arrows.flat()) {
    const [x,y]=rot(camera,point);
    xmin=Math.min(xmin,x-3);xmax=Math.max(xmax,x+3);ymin=Math.min(ymin,y-3);ymax=Math.max(ymax,y+3);
    widen(x,y);
  }
  for(const hole of options.marks||[]){
    widen(...rot(camera,hole[0]));
    for(const face of mark(hole))for(let i=1;i<=3;i++){  // No ring may be cut off by the edge.
      const [x,y]=rot(camera,face[i]);
      xmin=Math.min(xmin,x);xmax=Math.max(xmax,x);ymin=Math.min(ymin,y);ymax=Math.max(ymax,y);
    }
  }
  if(options.zoom){
    const [left,right,above,below]=Array.isArray(options.zoom)?options.zoom:Array(4).fill(options.zoom);
    xmin=Math.max(xmin,near[0]-left);xmax=Math.min(xmax,near[1]+right);
    ymin=Math.max(ymin,near[2]-above);ymax=Math.min(ymax,near[3]+below);
  }
  const scale=(size-12)*ss/Math.max(xmax-xmin,ymax-ymin);
  // Shaft and head are drawn as two instances, so that a hidden head can be found.
  for(const points of arrows)for(const faces of arrow(points,size*ss/255/scale))instances.push({faces,m:camera,t:[0,0,0]});
  for(const hole of options.marks||[])instances.push({faces:mark(hole),m:camera,t:[0,0,0]});
  const w=Math.ceil((xmax-xmin)*scale/ss)+12,h=Math.ceil((ymax-ymin)*scale/ss)+12;
  const W=w*ss,H=h*ss;
  const depth=new Float32Array(W*H).fill(-1e6),paint=new Uint32Array(W*H).fill(0xffffff);
  const normals=new Int8Array(W*H*3);
  const lamp=unit([-.45,-.82,.65]);
  // Assembly sequences keep new pieces at full contrast. Track which ones
  // survive the depth test so a hidden addition can get a different camera.
  const owners=previous>0||seams||outline||arrows.length||options.marks?.length?new Uint16Array(W*H):null;
  let partIndex=0;
  for(const {faces,m,t} of instances){
    partIndex++;
    function project(v){
      const [x,y,z]=rot(m,v);
      return [(x+t[0]-xmin)*scale+6*ss,(y+t[1]-ymin)*scale+6*ss,(z+t[2])*scale];
    }
    for(const [color,p,q,o] of faces) {
      const a=project(p),b=project(q),c=project(o);
      const u=diff(b,a),v=diff(c,a),n=cross(u,v);
      if(Math.abs(n[2])<1e-5) continue;
      const normal=unit(n[2]<0?n.map(x=>-x):n);
      const sun=dot(normal,lamp);
      const lit=.74+.32*Math.max(0,sun)+.11*normal[2]-.085*normal[1]-.055*normal[0];
      const shine=34*Math.pow(Math.max(0,dot(normal,[-.24,-.38,.893])),12);
      const [R,G,B]=color==='arrow'?arrowInk:rgb(color).map(v=>Math.min(252,Math.round(v*lit+shine)));
      const shade=(R<<16)|(G<<8)|B;
      const x0=Math.max(0,Math.ceil(Math.min(a[0],b[0],c[0]))),x1=Math.min(W-1,Math.floor(Math.max(a[0],b[0],c[0])));
      const y0=Math.max(0,Math.ceil(Math.min(a[1],b[1],c[1]))),y1=Math.min(H-1,Math.floor(Math.max(a[1],b[1],c[1])));
      for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
        const s=((x-a[0])*v[1]-(y-a[1])*v[0])/n[2],l=((y-a[1])*u[0]-(x-a[0])*u[1])/n[2];
        if(s< -1e-7||l< -1e-7||s+l>1.0000001)continue;
        const off=y*W+x,z=a[2]+s*u[2]+l*v[2];
        if(z<=depth[off])continue;
        depth[off]=z;paint[off]=shade;
        if(owners)owners[off]=partIndex;
        for(let i=0;i<3;i++)normals[off*3+i]=normal[i]*125;
      }
    }
  }
  const marks=[false,...parts.map(([,color],i)=>i>=previous&&light.has(Number(color)))];
  const marked=outline?contourMask(owners,marks,W,H,Math.max(2,Math.round(size*ss/420))):null;
  const rows=Buffer.alloc(h*(1+w*3));
  const edges=[1,-1,W,-W];
  const visible=Array(instances.length).fill(0);
  let k=0;
  for(let y=0;y<h;y++){
    rows[k++]=0;
    for(let x=0;x<w;x++){
      let R=0,G=0,B=0;
      for(let i=0;i<ss;i++)for(let j=0;j<ss;j++){
        const at=(y*ss+j)*W+x*ss+i;
        const ink=paint[at];
        let edge=0;
        if(ink!==0xffffff) for(const e of edges) {
          const v=at+e;
          // A face seen at a flat angle falls away fast. Only a step that its own slope doesn't explain is an edge.
          const slope=(e===1||e===-1?e*normals[3*at]:e/W*normals[3*at+1])/Math.max(1,normals[3*at+2]);
          const step=depth[at]-depth[v]-slope;
          if(step>3.5)edge=.78;
          else if(seams && owners[at]!==owners[v] && !edge)edge=.56;
          else if (Math.abs(step)<4 && !edge) {
            let cosine=0;
            for(let axis=0;axis<3;axis++)cosine+=normals[3*at+axis]*normals[3*v+axis];
            if(cosine<9900)edge=.44;
          }
        }
        if(marked?.[at]&&owners[at]<=parts.length){
          if(owners[at])visible[owners[at]-1]++;
          R+=contour[0];G+=contour[1];B+=contour[2];
          continue;
        }
        if(owners && owners[at]){
          visible[owners[at]-1]++;
          if(owners[at]<=previous){
            const grey=Math.round(148+.3*(ink&255)-65*edge);
            R+=grey;G+=grey+7;B+=grey+14;
            continue;
          }
        }
        const line=(ink>>16)<75?136:18;
        R+=(ink>>16)*(1-edge)+line*edge;G+=((ink>>8)&255)*(1-edge)+(line+10)*edge;B+=(ink&255)*(1-edge)+(line+19)*edge;
      }
      for(const value of [R,G,B])rows[k++]=Math.round(value/ss/ss);
    }
  }
  const png=Buffer.concat([
    Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([int(w),int(h),Buffer.from([8,2,0,0,0])])),
    ...credits(file).map(text=>chunk('tEXt',text)),
    chunk('IDAT',z.deflateSync(rows,{level:7})),chunk('IEND')
  ]);
  fs.writeFileSync(file,png);
  const areas=visible.map(n=>Math.round(n/ss/ss));
  const additions=previous>0||outline ? areas.slice(previous,parts.length) : [];
  additions.arrows=arrows.map((_,i)=>areas[parts.length+2*i]+areas[parts.length+2*i+1]);
  additions.heads=arrows.map((_,i)=>areas[parts.length+2*i+1]);
  additions.scale=scale/ss;
  // options.tags = [[text, point]] asks where these points are in the picture.
  additions.tags=(options.tags||[]).map(([text,point])=>{
    const [x,y]=rot(camera,point);
    return [text,[(x-xmin)*scale/ss+6,(y-ymin)*scale/ss+6]];
  });
  return additions;
}
module.exports={render,shape,rot,mul,add,diff,identity};
