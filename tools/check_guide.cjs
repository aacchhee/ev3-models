// Open every step of guides in the local build: node check_guide.cjs robot[:3,41,92] ...   Pictures of the named steps go to /tmp/cg*.png.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const R=path.resolve(process.env.EV3_SITE||'../brickstudio','build/quarto/_site/editor'), types={'.html':'text/html','.webp':'image/webp','.png':'image/png'};
const s=http.createServer((q,r)=>{try{const f=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(R+path.sep))throw Error('outside build');const b=fs.readFileSync(f);r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(b)}catch{r.writeHead(404);r.end()}}).listen(0,'127.0.0.1',async()=>{
  const b=await chromium.launch();
  await Promise.all([[1280,800,'en'],[390,844,'nb']].map(async([w,h,l])=>{
    for (const arg of process.argv.slice(2)) {
      const [id,shots='']=arg.split(':'), p=await (await b.newContext({viewport:{width:w,height:h}})).newPage(); let bad=0;
      p.on('pageerror',e=>console.log('ERR',id,e.message)); p.on('response',r=>{if(r.status()>399){bad++;console.log(r.status(),r.url())}});
      await p.goto(`http://localhost:${s.address().port}/build.html?lang=${l}&robot=${id}`); await p.locator('#stepNumber').waitFor();
      const n=await p.locator('#stepNumber option').count();
      for (let i=1;i<=n;i++) {
        await p.locator('#stepNumber').selectOption(String(i-1));
        const [over,images]=await p.evaluate(async()=>{const all=[...document.querySelectorAll('#drawings img')];await Promise.all(all.map(x=>x.decode()));return [document.body.scrollWidth-document.body.clientWidth,all.length]});
        if (over>1||!images) console.log(w,id,'step',i,{over,images});
        if (shots.split(',').includes(String(i))) await p.screenshot({path:`/tmp/cg-${id}-${w}-${i}.png`});
      }
      console.log(w,id,n,'steps, failed requests',bad); await p.close();
    }
  })); process.exit();
});
