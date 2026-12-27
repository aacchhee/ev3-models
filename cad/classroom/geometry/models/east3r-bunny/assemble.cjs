// node assemble.cjs  -  rebuild the reference pose, with measurements in studs.
// The linked photographs, inferred joints and limitations are listed in CREDITS.md.
'use strict';
const fs = require('node:fs'), path = require('node:path');
const X = [1,0,0], Y = [0,1,0], Z = [0,0,1], O = [0,0,0];
const mul = (v,t) => v.map(x=>x*t), neg = v=>mul(v,-1);
const add = (v,w)=>v.map((x,i)=>x+w[i]);
const cross = ([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
const unit = v=>mul(v,1/Math.hypot(...v));
const rot = (m,v)=>m.map(row=>row.reduce((s,a,i)=>s+a*v[i],0));
const transpose = m=>m[0].map((_,i)=>m.map(row=>row[i]));
const basis = (x,y,z=cross(x,y))=>transpose([x,y,z]);
const frame = (y,z)=>basis(cross(y,z),y,z);
const turn = deg=>[Math.cos(Math.PI*deg/180), Math.sin(Math.PI*deg/180),0];
const rz = deg=>basis(turn(deg),turn(deg+90));
const eye = basis(X,Y);
const mm = (a,b)=>transpose(transpose(b).map(v=>rot(a,v)));
const out = ['0 East3r Bunny - unpowered, braced head and ears. Adapted joins.',
  '0 Name: model.ldr','0 Author: EV3 RBF contributors',
  '0 // Adapted from East3r Bunny by Ahmad Sahar (Tomafuwi Productions), EV3Lessons.',
  '0 !LICENSE CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/',
  '0 // https://ev3lessons.com/RobotDesigns/instructions/EAST3RBUNNY.pdf',
  '0 // See CREDITS.md before using as an assembly reference.'];
// Horizontal 9L soles at the selected six-degree hub position.
let R = rz(-42.86989764584402), offset = O;
function group(label,origin,m,fn) {
  // The builder groups parts in local frames. steps.json orders assembly.
  if (!label) throw Error('Missing source');
  const a = offset,b = R;
  offset = add(a,rot(b,origin)); R = mm(b,m);
  fn(); offset = a; R = b;
}
function part(id,col,v,m=eye) {
  const W = mm(R,m), [i,j,k] = transpose(W);
  if (Math.hypot(...add(cross(i,j),neg(k)))>1e-6 ||
      [i,j,k].some(x=>Math.abs(Math.hypot(...x)-1)>1e-6)) throw Error(id);
  const pose = [...mul(add(offset,rot(R,v)),20), ...W.flat()].map(x=>+x.toFixed(7));
  out.push([1,col,...pose,id+'.dat'].join(' '));
}
const beam = (id,c,pos,length,axis)=>part(id,c,pos,frame(axis,length));
const axle = (id,c,pos,axis)=>part(id,c,pos,basis(axis,Math.abs(axis[1])<1e-8 ? Y : Z));
const black = (v,a=Z)=>axle(2780,0,v,a);
const blue = (v,a=Z)=>axle(6558,1,v,a);
const lift = 6;
const legangle = Math.atan2(3,4)*180/Math.PI+lift;
const legturn=rz(legangle);
const ankle=rot(legturn,[7.2,1.6,0]);
const sides = fn=>[-1,1].forEach(s=>fn(s,mul(Z,s)));

group('47-49. First 13L rail. Leave the studded axle and black pin projecting.',O,eye,()=>{
  beam(41239,0,[13,0,-4],X,Z);
  axle(6587,28,[19,0,-3],neg(Z));
  black([15,0,-3.5]);
});
group('52-53. Seat two red bush pins on the first 5L axle around the red tab.',O,eye,()=>{
  part(6536,4,[7,0,0],basis(Z,neg(X)));
  axle(32073,71,[7,0,0],Z);
  sides((s,z)=>axle(32054,4,[7,0,3*s],z));
});
group('53-54. Put the other grey axle in the third red bush pin. Fit both pairs at the motor.',O,eye,()=>{
  axle(32073,71,[9,0,0],Z);
  axle(32054,4,[9,0,-3],neg(Z));
  part('99550c01',15,[0,0,-4],basis(neg(Z),neg(Y)));
  part('99617c01',4,[0,0,-4],mm(rz(lift),basis(neg(Z),neg(Y))));
});
group('57-59. Second rail. Use the fourth hole here and seat the last red pin at the second motor.',O,eye,()=>{
  beam(41239,0,[13,0,4],X,Z);
  axle(6587,28,[19,0,3],Z);
  black([16,0,3.5]);
  part('99550c01',15,[0,0,4],basis(neg(Z),neg(Y)));
  part('99617c01',4,[0,0,4],mm(rz(lift),basis(neg(Z),neg(Y))));
  axle(32054,4,[9,0,3],Z);
});
sides((s,z)=>{
  group((s<0?'68-69':'72-73')+' Prepare the 11L red rail, stopped axle and three pins.',O,eye,()=>{
    beam(32525,4,[4,0,6*s],X,Z);
    part(32209,72,[0,0,4.65*s],mm(rz(lift),basis(neg(z),Y)));
    blue([7,0,6*s],neg(z));
    black([8,0,6.5*s]); black([9,0,5.5*s]);
  });
  group((s<0?'70-71':'74-75')+' Fit the outer tab and inner bent link to the matching motor.',O,eye,()=>{
    part(42003,4,[7,0,7*s],basis(Y,X));
    part(32271,0,add(ankle,mul(z,2)),mm(legturn, frame(Z,neg(X))));
  });
});
group('78-79. Fit two pins and one short axle per grey bracket.',O,eye,()=>{
  sides((s,z)=>{
    part(63869,71,[11,6,5*s],basis(Z,neg(Y)));
    axle(32062,4,[11,6,4.5*s],z);
    for(const d of [4,5]) black([10.5,5,d*s],X);
  });
});
const wing=(s,z)=>{
  part(32009,0,[19,6,4*s],frame(neg(Z),X));
  black([14,6,3.5*s]);
  axle(3673,71,[15,6,4.5*s],z);
};
group('81-83. Pin the first bent beam. Grey out, black in.',O,eye,()=>wing(-1,neg(Z)));
group('84-86. Grey pins face inwards at the frame. Fit the side pins.',O,eye,()=>{
  part(64179,71,[15,6,0]);
  sides((s,z)=>{
    black([16,6,3.5*s]);
    axle(3673,71,[15,6,2.5*s],z);
  });
});
group('87-89. Mirror the other bent beam.',O,eye,()=>wing(1,Z));
sides((s,z)=>{
 const pivot=[15,6,3*s],paw=rz(91.93852668);
 group((s<0?'101-102':'106-107')+' Fit the black pins to the bent beam. Check the offset for this side.',pivot,paw,()=>{
   part(32271,0,[1,0,s],frame(Z,X));
   for (const x of (s<0?[2,7]:[2,5]))black([x,0,1.5*s]);
 });
 group((s<0?'102-103':'107-108')+' Fit the outer rail and the two teeth on their grey axle.',pivot,paw,()=>{
   beam(40490,0,[4,0,2*s],X,Z);
   part(4519,71,[8.2,1.6,s],basis(Z,[-.8,.6,0]));
   for(const d of [0,2]) part(41669,15,[8.2,1.6,d*s],frame(Z,[-.8,.6,0]));
 });
 group((s<0?'104-105':'109-110')+' Add the short arm and inner rail. Seat both on the grey pins.',pivot,paw,()=>{
   beam(32316,0,[6,0,0],X,Z);
   beam(40490,0,[4,0,-s],X,Z);
   blue([4,0,0],z);
   if(s<0){black([7,0,-.5*s]);black([8,0,-.5*s]);}
   else blue([7,0,s],neg(z));
 });
});
// PDF pp.90-100. Coordinates are relative to the studded axle at the heel.
sides((s,z)=>{
 const start=s<0?90:96;
 const at=(x,y,depth)=>[x,y,s*depth];
 const onLeg=(p,text,fn)=>group((p+start)+'. '+text,ankle,legturn,fn);
 const cuff=[-3,-8,0], tab=[-5,0,0];
 const line=add(tab,neg(cuff)), len=Math.hypot(...line);
 const along=(len*len+54.4-36)/(2*len);
 const across=Math.sqrt(54.4-along*along);
 const elbow=add(cuff,add(mul(unit(line),along),mul(cross(Z,unit(line)),across)));
 const run=rot(rz(-Math.atan2(1.6,7.2)*180/Math.PI),unit(add(cuff,neg(elbow))));
 const roll=add(mul(run,.6),mul(cross(Z,run),.8));
 const atDepth=(v,h)=>add(v,mul(z,h));
 onLeg(1,'Fit the outer crank and the two black pins between paw rails.',()=>{
    part(32271,0,at(0,0,7),frame(Z,neg(X)));
    black(at(-5,0,7.5));
    beam(40490,0,at(1,0,5),X,Z);
    black(at(-2,0,4.5));black(at(0,0,4.5));
 });
 onLeg(1,'Put the studded axle through the heel. Use the next round hole for the revised swivel.',()=>{
    part(32009,0,at(0,-8,8),frame(neg(Z),neg(Y)));
    axle(6587,28,at(0,0,7.1),z);
    part(43093,1,atDepth(cuff,8.5),basis(z,roll));
 });
 onLeg(2,'Seat the bent upper link and close the straight return with the blue axle pin.',()=>{
    part(32271,0,atDepth(elbow,9),frame(Z,run));
    part(43093,1,atDepth(elbow,8.5),basis(z,run));
    beam(32524,0,atDepth(mul(add(elbow,tab),.5),8),unit(add(elbow,neg(tab))),Z);
 });
 onLeg(2,'Put the two grey four-pin blocks across the first three holes of each sole rail.',()=>{
    part(48989,71,at(-2,0,6),basis(Y,X));
    beam(40490,0,at(1,0,4),X,Z);
    part(48989,71,at(-2,0,3),basis(Y,X));
 });
 onLeg(3,'Push the grey axle through both curved claws and the sole. Lock with both bushes.',()=>{
    axle(32073,71,at(4,0,4.5),Z);
    for(const q of [-1,1]){
       part(98347,15,at(4,0,4.5+1.25*q),mm(rz(-5),basis(Z,Y)));
       part(3713,4,at(4,0,4.5+2*q));
    }
 });
});

group('113-115. Assemble the short black blocks behind the red saddle mounts.',O,eye,()=>{
 sides((s,z)=>{
    part(42003,4,[11,-1,2*s],basis(Z,X));
    part(60483,0,[10,-1,3*s],frame(Z,Y));
    axle(32062,4,[10,-1,2.5*s],z);
    black([10,0,3.5*s]);
 });
});
group('116-118. Fit the middle of the transverse bar to the red tab. Engage both axle pins.',O,eye,()=>{
  beam(32278,0,[6,-1,0],Z,Y);
  black([6,-.5,0],Y);
  sides((s,z)=>axle(43093,1,[6,-.5,7*s],Y));
});
sides((s,z)=>{
 group('119-121. Build a longitudinal rail with the two controller pins facing up.',O,eye,()=>{
  beam(32278,0,[5,-2,2*s],X,Y);
  for (const x of [-2,10]) black([x,-2.5,2*s],Y);
  for (const x of [6,11,12]) black([x,-1.5,2*s],Y);
 });
});
group('122-129. Route the leads before pressing the battery case onto the four pins. Cables omitted.',O,eye,()=>{
  part(95646,15,[4,-7,0],basis(neg(Z),Y));
});

// Place the motor carrier after staging the other independent modules.
// Stage order describes checks, not an installation path. Join to rails before adding shoulders.
group('39-46 adapted. Key the short spacers on the motor tabs before adding the side carriers.',O,eye,()=>{
 part(99455,15,[20.5,2,0],basis(neg(Z),neg(Y)));
 sides((s,z)=>{
    part(60483,0,[18,0,2*s],frame(Z,neg(X)));
    axle(32062,4,[18,0,1.5*s],z);
 });
});
sides((s,z)=>{
 group((s<0?'39-42, 47-49':'43-46, 57-61')+' adapted. Align the L pair and the red block. Mate the 3L pins with motor, shoulder and side rail.',O,eye,()=>{
    part(32526,0,[20,3,2*s],frame(Z,neg(X)));
    part(32140,0,[19,0,3*s],frame(neg(Z),Y));
    part(6536,4,[18,0,3*s],basis(Y,neg(X)));
    blue([20,3,2*s],z);
    blue([19,3,3*s],neg(z));
    blue([17,0,3*s],z);
 });
 group((s<0?'62-64':'65-67')+' adapted. Fit the short return on the offset rail pin and both middle holes of the long corner.',O,eye,()=>{
    part(32140,0,[16,3,3*s],frame(neg(Z),neg(Y)));
    black([16,1,2.5*s]);black([16,2,2.5*s]);
 });
});

// X runs along the muzzle. A 3-pitch tie joins the frame hole two pitches behind
// the fork to the motor bracket hole four back and one up.
const neckAngle=(Math.atan2(1,4)+Math.acos(3/Math.sqrt(17)))*180/Math.PI;
const origin=[23,2,0], head=rz(neckAngle);
const section=(label,fn)=>group(label,origin,head,fn);
group('2-4. Idle fork, motors disconnected. Use no bevel gears or output axle.',O,eye,()=>{
 sides((s,z)=>part(43093,1,[20.5,2,s],basis(X,Y)));
 part(87408,0,[20.5,2,0],basis(Y,neg(X)));
});
section('2-6. Place the 9L shaft in the fork and centre frame. Fit a red bush on each side.',()=>{
 part(64178,71,O,basis(Z,Y));
 axle(60485,71,O,Z);
 sides((s,z)=>{
   blue([-3,0,2*s],neg(Y)); black([1,.5,2*s],Y);
   part(3713,4,[0,0,3*s]);
   part(6536,4,[0,0,4*s],basis(Z,X));
   blue([1,0,4*s],neg(Y));
 });
});
section('7-10. Add both 3 x 5 bends and fit the 7L bridge.',()=>{
 sides((s,z)=>part(32526,0,[-3,1,2*s],basis(z,mul(Y,-s))));
 beam(32524,0,[-3,-1,0],Z,Y);
});
sides((s,z)=>{
 section('8-10, 41-46. Fit the outer spacer on its own two pins.',()=>{
   part(60483,0,[-1,0,3*s],frame(Z,neg(X)));
   black([-4,0,2.5*s]);
   blue([-2,0,3*s],neg(z));
 });
 group('41-46. Add the rigid neck support between the carrier and frame.',O,eye,()=>{
   const A=[19,1,0], B=add(origin,rot(head,[-2,0,0])), v=unit(add(B,neg(A)));
   black([19,1,3.5*s]);
   beam(32316,0,add(add(A,v),mul(z,4)),v,Z);
 });
});
section('11-14. Two spaced pairs of long bends.',()=>{
 sides((s,z)=>{
   for(const y of [-2,-3])part(32271,0,[-4,y,3*s],frame(mul(Y,s),X));
   blue([-3,-2,3*s],Y); blue([1,-3,3*s],neg(Y));
 });
});
section('15-17. Assemble the adapted nose.',()=>{
 beam(32524,0,[1,-4,0],Z,Y);
 part(42003,4,[1,-3,1],basis(X,Z));
 part(6536,4,[1,-3,-1],basis(X,neg(Z)));
 part(60483,0,[0,-3,-1],frame(X,Z));
 axle(32062,4,[.5,-3,-1],X);
 axle(3706,0,[2.5,-3,0],X);
 part(57585,71,[5,-3,0],frame(X,Y));
 sides((s,z)=>black([1,-3.5,2*s],Y));
});
section('18-19. Fit both white cheeks.',()=>{
 sides((s,z)=>part(s>0?64683:64391,15,[-1,-1,4*s],basis(neg(Z),Y)));
});

section('20-27. Two tall brow carriers and the eyes.',()=>{
 sides((s,z)=>{
   part(32526,0,[-5,-4,3*s],frame(neg(Z),Y));
   black([-5,0,2.5*s]);
   part(32009,0,[-5,-6,4*s],basis(Y,neg(Z)));
   blue([-5,-3,4*s],neg(z)); black([-5,-4,3.5*s]);
   black([-1,-6,4.5*s]); part(42610,71,[-1,-6,5*s]);
   part(s>0?61070:61071,15,[1,-6,3*s],basis(Z,Y));
   for(const x of [0,2])black([x,-6,3.5*s]);
 });
});

const P=[-5,-3,0], Q=[-3,-6,0];
// The ear ball lies three pitches from the root. Both sockets are five apart.
const angle=Math.acos(-.5/Math.sqrt(13))-Math.atan2(2,3);
const d=[-Math.sin(angle),-Math.cos(angle),0], v=add(P,mul(d,3));
const ear=basis(cross(Z,d),Z,d);
sides((s,z)=>{
 section('28-34. Pair long white panels with a red 11L spine per ear.',()=>{
   const T=(r,h)=>add(add(P,mul(d,r)),mul(Z,h));
   beam(32525,4,T(5,5*s),d,Z);
   for (const q of [-1,1]) {
      part(q<0?64681:64393,15,T(4,5*s+q),mm(ear,basis(mul(X,-q),mul(Y,-q))));
   }
   for(const r of [6,8])blue(T(r,5*s),z);
   beam(32523,0,T(2,4*s),d,Z);
   for(const r of [1,2])black(T(r,4.5*s));
 });
 section('35-38. Brace each ear using both ball joints.',()=>{
   for (const x of [v,Q])axle(6628,0,add(x,mul(z,3.5)),z);
   part(32005,0,add(v,mul(z,3)),frame(Z,unit(add(Q,neg(v)))));
 });
});


section('20-24. Tyres around the wheel eyes.',()=>{
 sides(s=>part(50951,256,[-1,-6,5*s]));
});

// References are one-based in the local construction order above.
const placements = out.filter(line=>line.startsWith('1 '));
const steps = JSON.parse(fs.readFileSync(path.join(__dirname,'steps.json'),'utf8'));
const ordered = steps.flatMap(step=>step.refs);
if(ordered.length!==placements.length || new Set(placements).size!==placements.length ||
   new Set(ordered).size!==placements.length ||
   ordered.some(i=>!Number.isInteger(i)||i<1||i>placements.length))
  throw Error('Every placement must occur exactly once');
const model = out.filter(line=>line.startsWith('0 '));
steps.forEach(({page,refs},index)=>{
  if(index) model.push('0 STEP');
  model.push('0 // Adaptation - compare EAST3RBUNNY.pdf p. '+page);
  for(const i of refs) model.push(placements[i-1]);
});
fs.writeFileSync(path.join(__dirname,'model.ldr'),model.join('\n')+'\n');
console.log(steps.length+' stages, '+placements.length+' placements');
