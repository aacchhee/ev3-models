// shot.cjs GUIDE OUTDIR step,step,... [lang] : screenshots of guide steps as a student sees them (desktop 1250x800)
const {chromium}=require('playwright');
(async()=>{const [id,out,list,lang='en']=process.argv.slice(2);require('fs').mkdirSync(out,{recursive:true});
 const b=await chromium.launch(),p=await b.newPage({viewport:{width:1250,height:800}});
 const err=[];p.on('pageerror',e=>err.push(e.message));
 await p.goto('file://'+(process.env.EV3_SITE||'../brickstudio')+'/studio/dist/editor/build.html');
 await p.locator('#lang').selectOption(lang);
 await p.locator('[data-id="'+id+'"]').dispatchEvent('click');
 const n=await p.locator('#stepNumber option').count();
 const steps=list==='all'?Array.from({length:n},(_,i)=>i+1):list.split(',').map(Number);
 for(const s of steps){await p.locator('#stepNumber').selectOption(String(s-1));
  await p.evaluate(()=>Promise.all([...document.querySelectorAll('#drawings img')].map(i=>i.decode().catch(()=>{}))));
  await p.screenshot({path:out+'/'+String(s).padStart(3,'0')+'-'+lang+'.png'});}
 console.log(id,n,'steps',err.length?err:'no page errors');await b.close();})();
