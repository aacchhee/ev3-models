// Orthographic software renderer for static LDraw teaching plates.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib');
const source=require(process.env.EV3_CAD_SOURCE || '../../build/cad.json');
const palette={0:'303c49',1:'1662c8',2:'00a06c',4:'d32222',7:'a2a6af',14:'ffc929',15:'edf1f4',16:'adb5bd',19:'cab680',25:'fc9637',28:'897d62',47:'dee8ee',71:'abb3bd',72:'69737e',80:'999fa5',135:'a5acb6',179:'adb4bc',256:'252c34',32:'19272d',324:'d95930',494:'c4c5c6',334:'cba254',10:'99c9b7',8:'535866',151:'d8dce2'};
// Cables, with the same numbers as in cad/variants/draw.py.
Object.assign(palette,{901:'1662c8',902:'d35400',903:'7b3fa0',904:'00875f',905:'b0306a',906:'27323b',907:'8c6d00'});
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
function arrow([from,to],radius){
  const span=diff(to,from),length=Math.sqrt(dot(span,span)),axis=unit(span);
  const u=unit(cross(axis,Math.abs(axis[1])<.9?[0,1,0]:[1,0,0])),v=cross(axis,u);
  const head=Math.min(radius*7,length*.6),sides=14,faces=[];
  const at=(along,r,i)=>from.map((n,k)=>n+axis[k]*along
    +r*(u[k]*Math.cos(2*Math.PI*i/sides)+v[k]*Math.sin(2*Math.PI*i/sides)));
  for(let i=0;i<sides;i++){
    const [a,b,c,d]=[at(0,radius,i),at(0,radius,i+1),at(length-head,radius,i),at(length-head,radius,i+1)];
    const [e,f]=[at(length-head,radius*2.9,i),at(length-head,radius*2.9,i+1)];
    faces.push(['arrow',a,b,d],['arrow',a,d,c],['arrow',c,d,f],['arrow',c,f,e],['arrow',e,f,to]);
  }
  return faces;
}
// A ring marks the mouth of a hole that takes a new part. It lies flat on the part and hides with the hole.
function ring([centre,normal,outline],width){
  // A cross comes from the receiver's axle-hole primitive, including its rotation.
  if (outline) {
    const middle=centre.map((c,k)=>c+.8*normal[k]);
    return outline.map((point,i)=>['arrow',middle,point,outline[(i+1)%outline.length]]);
  }
  const inner=Math.min(7.4,10.4-width),outer=inner+width;
  const n=unit(normal),u=unit(cross(n,Math.abs(n[1])<.9?[0,1,0]:[1,0,0])),v=cross(n,u),sides=36,faces=[];
  const at=(r,i)=>centre.map((c,k)=>c+n[k]*.8+r*(u[k]*Math.cos(2*Math.PI*i/sides)+v[k]*Math.sin(2*Math.PI*i/sides)));
  for(let i=0;i<sides;i++){
    const [a,b,c,d]=[at(inner,i),at(inner,i+1),at(outer,i),at(outer,i+1)];
    faces.push(['arrow',a,b,d],['arrow',a,d,c]);
  }
  return faces;
}
function render(parts,eye,size,file,ss=2,up=[0,-1,0],previous=0,options={}){
  // The field guides pass the outline flag on its own. Arrows are pairs of points in model units, rings are [mouth, outward normal, optional cross outline].
  // With rings an arrow starts behind the new part that it belongs to and ends inside the ring.
  // focus: points that the picture must show. The rest of the model is cut off at its edges.
  const {seams=false,outline=options===true,arrows=[],rings=[],focus=null,over=!rings.length,credits=require('./credits.cjs').texts}=options;
  const f=unit(eye),r=unit(cross(up,f)),d=cross(r,f);
  // LDraw has positive Y down. Right-handed view.
  const camera=[...r,...d,...f];

  let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
  const instances=parts.map(([id,col,pos=[0,0,0],mat=identity])=>{
    const faces=shape(id,col),m=mul(camera,mat),t=rot(camera,pos);
    for(const F of faces) for(let i=1;i<=3;i++){
      const [x,y]=add(rot(m,F[i]),t);
      if(x<xmin)xmin=x;if(x>xmax)xmax=x;
      if(y<ymin)ymin=y;if(y>ymax)ymax=y;
    }
    return {faces,m,t};
  });
  for(const pair of arrows) for(const point of pair) {
    const [x,y]=rot(camera,point);
    xmin=Math.min(xmin,x-3);xmax=Math.max(xmax,x+3);ymin=Math.min(ymin,y-3);ymax=Math.max(ymax,y+3);
  }
  if(focus){
    const all=[xmin,xmax,ymin,ymax],seen=focus.map(p=>rot(camera,p));
    const span=(axis,low,high)=>{  // At least 160 LDU, and never beyond the model.
      const values=seen.map(p=>p[axis]),middle=(Math.min(...values)+Math.max(...values))/2;
      const half=Math.max(80,(Math.max(...values)-Math.min(...values))/2+30);
      return [Math.max(low,middle-half),Math.min(high,middle+half)];
    };
    [xmin,xmax]=span(0,all[0],all[1]);[ymin,ymax]=span(1,all[2],all[3]);
    // A strip would show too little of the robot, so its short side grows.
    const widen=(low,high,least,floor,roof)=>{
      const more=Math.max(0,least-(high-low))/2;
      return [Math.max(floor,low-more),Math.min(roof,high+more)];
    };
    [xmin,xmax]=widen(xmin,xmax,(ymax-ymin)*.8,all[0],all[1]);[ymin,ymax]=widen(ymin,ymax,(xmax-xmin)*.8,all[2],all[3]);
  }
  const scale=(size-12)*ss/Math.max(xmax-xmin,ymax-ymin);
  const thick=Math.min(rings.length?2.5:Infinity,size*ss/255/scale);  // The head stays inside the ring.
  for(const pair of arrows)instances.push({faces:arrow(pair,thick),m:camera,t:[0,0,0]});
  for(const mouth of rings)instances.push({faces:ring(mouth,Math.min(4,8*size*ss/1200/scale)),m:camera,t:[0,0,0]});
  const w=Math.ceil((xmax-xmin)*scale/ss)+12,h=Math.ceil((ymax-ymin)*scale/ss)+12;
  const W=w*ss,H=h*ss;
  const depth=new Float32Array(W*H).fill(-1e6),paint=new Uint32Array(W*H).fill(0xffffff);
  const normals=new Int8Array(W*H*3);
  const lamp=unit([-.45,-.82,.65]);
  // Assembly sequences keep new pieces at full contrast. Track which ones
  // survive the depth test so a hidden addition can get a different camera.
  const owners=previous>0||seams||outline||arrows.length?new Uint16Array(W*H):null;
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
        // An arrow stays readable where a placed part would cover it.
        if(z<=depth[off]&&!(over&&color==='arrow'&&owners[off]<=previous))continue;
        depth[off]=z;paint[off]=shade;
        if(owners)owners[off]=partIndex;
        for(let i=0;i<3;i++)normals[off*3+i]=normal[i]*125;
      }
    }
  }
  const marks=[false,...parts.map(([,color],i)=>i>=previous&&light.has(Number(color)))];
  const marked=outline&&(previous>0||outline==='all')?contourMask(owners,marks,W,H,Math.max(2,Math.round(size*ss/420))):null;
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
          // A face seen almost edge-on falls away just as fast on both sides of the pixel. That is no edge.
          const fall=depth[at]-depth[v],before=(depth[at-e]??-1e6)-depth[at];
          if(fall>3.5&&Math.abs(fall-before)>1.5)edge=.78;
          else if(seams && owners[at]!==owners[v] && !edge)edge=.56;
          else if (Math.abs(depth[at]-depth[v])<4 && !edge) {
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
  const areas=visible.map(n=>Math.round(n/ss/ss));
  const additions=previous>0||outline ? areas.slice(previous,parts.length) : [];
  additions.arrows=areas.slice(parts.length);
  // How much of each arrow head can be seen, and how long the arrow is in the picture.
  additions.heads=arrows.map(([from,to],i)=>{
    const spot=p=>{const [x,y]=rot(camera,p);return [(x-xmin)*scale+6*ss,(y-ymin)*scale+6*ss];};
    const [a,b]=[spot(from),spot(to)],long=Math.hypot(b[0]-a[0],b[1]-a[1]),head=Math.min(thick*scale*7,long*.6);
    let seen=0;
    for(let k=1;k<=20;k++) {
      const back=long?k/20*head/long:0,x=Math.round(b[0]+(a[0]-b[0])*back),y=Math.round(b[1]+(a[1]-b[1])*back);
      if(owners[y*W+x]===parts.length+i+1)seen++;
    }
    return [seen/20,Math.round(long/ss)];
  });
  // Where nothing of this step is drawn, as rows of 40 cells: a corner of . can take a small picture.
  additions.grid=Array.from({length:40},(_,j)=>Array.from({length:40},(_,i)=>{
    for(let y=Math.floor(j*H/40);y<(j+1)*H/40;y+=ss*2)for(let x=Math.floor(i*W/40);x<(i+1)*W/40;x+=ss*2)if(owners?.[y*W+x]>previous)return '#';
    return '.';
  }).join(''));
  additions.size=[w,h];additions.scale=scale/ss;
  if(options.tags) {
    additions.labels = Object.fromEntries(Object.entries(options.tags).map(([name,p])=>{
      const [x,y]=rot(camera,p);
      return [name,[(x-xmin)*scale/ss+6,(y-ymin)*scale/ss+6]];
    }));
  }
  if(!file)return additions;  // Only the visible areas are wanted, to compare views.
  const png=Buffer.concat([
    Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([int(w),int(h),Buffer.from([8,2,0,0,0])])),
    ...credits(file).map(text=>chunk('tEXt',text)),
    chunk('IDAT',z.deflateSync(rows,{level:7})),chunk('IEND')
  ]);
  fs.writeFileSync(file,png);
  return additions;
}
module.exports={render,shape,rot,mul,add,diff,identity};
