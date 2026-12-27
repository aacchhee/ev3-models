// guidetext.cjs SITE OUT id id ... : write every step of a guide (page, pictures, parts, four texts) as Markdown
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [site,out,...ids]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),p=await b.newPage({viewport:{width:1250,height:800}});
await p.goto('file://'+site+'/build.html');
for(const id of ids){await p.locator('[data-id="'+id+'"]').dispatchEvent('click');const n=await p.locator('#stepNumber option').count();
 const head=await p.evaluate(()=>({title:document.querySelector('#title').textContent,summary:document.querySelector('#summary').textContent,ports:document.querySelector('#ports')?.innerText,mark:document.querySelector('#mark')?.textContent}));
 let md=`# ${head.title}\n\nSummary: ${head.summary}\nPorts: ${(head.ports||'').replace(/\s+/g,' ')}\n\n`;
 for(let s=1;s<=n;s++){await p.locator('#stepNumber').selectOption(String(s-1));
  md+=await p.evaluate(s=>{const st=[...document.querySelectorAll('.step')].find(x=>x.offsetParent);const ch=st.closest('.chapter');
   const imgs=[...document.querySelectorAll('#drawings img')].map(i=>decodeURI(i.getAttribute('src')).replace(/^.*illustrations/,'illustrations'));
   return `## Step ${s}`+(ch.querySelector('.step')===st?' · chapter: '+[...ch.querySelectorAll('h2 span')].map(x=>x.textContent).join(' / '):'')+`\nAuthor page: ${st.dataset.page}\nPictures: ${imgs.join(', ')}\nGrey line: ${document.querySelector('#frameHint')?.offsetParent?document.querySelector('#frameHint').textContent:'-'}\nParts box: ${[...document.querySelectorAll('.inventory strong')].map(x=>x.parentElement.innerText.replace(/\s+/g,' ').trim()).join(', ')||'-'}\n`+[...st.querySelectorAll('span[lang]')].map(x=>{const l=[...x.querySelectorAll('.line')].map((y,i)=>(i+1)+') '+y.textContent.trim());return `- ${x.lang}: ${l.length?l.join(' '):x.textContent}`;}).join('\n')+'\n\n';},s);}
 fs.writeFileSync(out+'/'+id+'.md',md);console.log(id,n);await p.locator('#list').click();}
await b.close();})();
