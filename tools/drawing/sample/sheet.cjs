const {chromium}=require('playwright'),fs=require('fs');
const I=(id,n)=>`<div class=p><img src="out/i-${id}.png"><b>${n}×</b></div>`;
const T={a:['A','Placed parts pale, new parts in full colour with a violet outline'],b:['B','Placed parts pale, new parts in full colour'],c:['C','Everything in full colour, as in LEGO’s guide']};
const S={s1:{n:1,parts:[['32209-72',1],['32269-0',1],['56145-0',1],['32123b-14',1]]},
 s2:{n:2,parts:[['4519-71',4],['32034-4',2],['32184-4',2],['32054-4',4],['32526-0',2]],group:1},
 s3:{n:3,parts:[['64681-15',1],['64393-15',1],['2780-0',4]]}};
const card=(k,v)=>`<section><h2><i>${T[v][0]}</i>${T[v][1]}</h2><div class=card><div class=top><span class=n>${S[k].n}</span><div class=box>${S[k].parts.map(p=>I(...p)).join('')}</div></div>
${S[k].group?`<div class=grp>${[['s2g1-b',1],['s2g2-c',2],['s2g3-c',3]].map(([f,n])=>`<div><b>${n}</b><img src="out/${f}.png"></div>`).join('')}</div>`:''}
<div class=main><img src="out/${k}-${v}.png"></div></div></section>`;
const css=`*{box-sizing:border-box;margin:0}body{font:16px "DejaVu Sans",Arial,sans-serif;background:#eef4f1;color:#17332a;padding:22px;width:2000px}
main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}h2{font-size:18px;font-weight:600;display:flex;gap:12px;align-items:center;min-height:52px;margin-bottom:8px}
h2 i{font-style:normal;background:#17332a;color:#fff;border-radius:50%;width:36px;height:36px;display:grid;place-items:center;flex:none}
.card{background:#fff;border-radius:14px;padding:16px;border:1px solid #cfe0d8;height:var(--h);display:flex;flex-direction:column}
.top{display:flex;gap:16px;align-items:flex-start}.n{font-size:52px;font-weight:700;line-height:1}.box{background:#dff3ea;border:1.5px solid #7fc9ab;border-radius:10px;padding:8px 12px;display:flex;gap:16px}
.p{display:flex;flex-direction:column;align-items:center;gap:4px;justify-content:flex-end}.p img{height:58px;max-width:78px;object-fit:contain;mix-blend-mode:multiply}
.grp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1.15fr);border:1.5px solid #e2b24b;background:#fff8e6;border-radius:10px;margin-top:12px;padding:6px 10px;gap:12px}
.grp div{display:flex;align-items:center;gap:6px;min-width:0}.grp b{font-size:20px;align-self:flex-start}.grp img{width:calc(100% - 22px);min-width:0;mix-blend-mode:multiply}
.main{flex:1;display:grid;place-items:center;min-height:0;padding-top:10px}.main img{max-width:100%;max-height:100%;min-height:0}`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:2000,height:300},deviceScaleFactor:2});
for(const [k,h] of [['s1',600],['s2',690],['s3',560]]){
 fs.writeFileSync('t.html',`<meta charset=utf8><style>${css}</style><main style="--h:${h}px">${['a','b','c'].map(v=>card(k,v)).join('')}</main>`);
 await p.goto('file://'+process.cwd()+'/t.html');await p.screenshot({path:`out/sheet-${k}.png`,fullPage:true});}
await b.close()})();
