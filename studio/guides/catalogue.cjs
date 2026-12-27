const assert = require('node:assert/strict');
const fs = require('node:fs');
const yaml = require('yaml');
const escapeText = text=>text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');

function translations(values, actionLines=false) {
  assert.ok(Array.isArray(values) && values.length===4);
  return ['en','nb','ru','de'].map((lang,i)=>{
    const text=values[i];
    assert.ok(typeof text==='string' && text.trim());
    const safe=escapeText(text.trim());
    if (actionLines) {
      // Keep one selectable language span per caption. Preserve the authored
      // actions and their text spacing for the plate's accessible name.
      const rows=safe.split('\n').map(line=>'<bdi class="line" role="listitem">'+line+'</bdi>');
      return '<span lang="'+lang+'"><bdi class="lines numbered" role="list">'+rows.join(' ')+'</bdi></span>';
    }
    return '<span lang="'+lang+'">'+safe.replaceAll('\n','<br>')+'</span>';
  }).join('');
}

// An author's building pages in building order, such as "7 3-6 8-17". A page without a note of ours
// becomes a step of its own just before the next page that has one.
function everyPage(order,chapters,pages,text) {
  const rows=order.split(' ').flatMap(range=>{
    const [from,to=from]=range.split('-').map(Number);
    assert.ok(from>0 && from<=to && to<=pages,range);
    return Array.from({length:to-from+1},(_,i)=>from+i);
  });
  assert.equal(new Set(rows).size,rows.length);
  let at=0;
  const filled=chapters.map(({title,steps})=>({title,steps:steps.flatMap(step=>{
    // A drawing of ours without an author page stays where it is.
    if (step.page==null) return [step];
    const end=rows.indexOf(step.page,Math.max(at-1,0));
    assert.ok(end>=0,'page '+step.page+' is out of order');
    const before=rows.slice(at,end).map(page=>({page,text}));
    at=end+1;
    return [...before,step];
  })}));
  filled.at(-1).steps.push(...rows.slice(at).map(page=>({page,text})));
  return filled;
}

// Quarto includes the same translated chapters in the native and browser readers.
// Image paths stay out of the HTML until a student opens a particular drawing.
module.exports=function catalogue(get,urls,dir,dist,excluded,own) {
  const html=[], supplements={}, art=dist+'/illustrations';
  require('./cad/credits.cjs').check('guides/lessons/cad-tracked');
  const assemblies=yaml.parse(get('lessons/assemblies.yml'));
  const plates=new Set();
  function plateName(name) {
    assert.ok(typeof name==='string' && /^[a-z0-9-]+$/.test(name),name);
    if (!plates.has(name)) {
      fs.mkdirSync(art+'/assemblies',{recursive:true});
      fs.copyFileSync('guides/lessons/cad-tracked/'+name+'.png',art+'/assemblies/'+name+'.png');
      plates.add(name);
    }
    return name;
  }
  const {asDrawn}=yaml.parse(get('labels.yml'));
  for (const file of ['kits','partners','ev3lessons']) {
    const lessons=yaml.parse(get('lessons/'+file+'.yml'));
    for (const [id,lesson] of Object.entries(lessons)) {
      const [family,module]=id.split('/');
      // Retain the original source links, but never stage two courses with the same ID.
      if (excluded.has(family) || (own[family] && (!module || own[family].modules?.includes(module)))) continue;
      assert.ok(Object.hasOwn(urls,id) && !supplements[id] && /^[\w-]+(\/[\w-]+)?$/.test(id),id);
      const {pages=0,credit,license,chapters,sourceOnly}=lesson;
      assert.ok(Number.isInteger(pages) && pages>=0 && pages<=2000 && chapters.length,id);
      translations(credit);
      if (sourceOnly) {
        assert.equal(pages,0,id);
        supplements[id]={sourceOnly:true};
        continue;
      }
      if (license) assert.equal(license,'https://creativecommons.org/licenses/by-nc-sa/4.0/');
      // Save each of these redrawn guides separately, including its source sheets.
      const pictures=['robot-arm','cor3','quadcopter','quadcopter/controller'].includes(id) ? new Set() : null;
      let bytes=0;
      for (let page=1;page<=pages;page++) {
        const path='ev3lessons/'+id+'/'+page+'.webp';
        const input='guides/lessons/'+path;
        bytes+=fs.statSync(input).size;
        fs.mkdirSync(art+'/ev3lessons/'+id,{recursive:true});
        fs.copyFileSync(input,art+'/'+path);
        pictures?.add(path);
      }
      supplements[id]={pages,bytes,credit,license};
      if (lesson.cover) {
        supplements[id].cover=plateName(lesson.cover);
        pictures?.add('assemblies/'+lesson.cover+'.png');
      }
      html.push('<div id="guide-'+id+'" class="course" hidden>');
      if (lesson.actionLines===true) {
        supplements[id].redrawn=true;
        // Leave room for the numbered actions under these plates on phones.
        const page='#workshop:has([id="guide-'+id+'"]:not([hidden]))';
        // The drawing includes its step number and parts box in the top left.
        html.push('<style>'+
          page+' #drawings .lead{grid-template-rows:auto 1fr;row-gap:.2rem}'+
          page+' #drawings .lead>b{position:static}'+
          page+' .stepBar{position:relative}'+
          '@media(max-width:42rem){'+
          page+' #drawings .lead .plate{height:clamp(12rem,calc(var(--screen) - 35rem),29rem)}'+
          page+' #guideContent .lines{line-height:1.3}'+
          page+' #guideContent .line{margin-top:.25rem}'+
          page+' #guideContent h2{margin-top:.2rem}'+
          '}</style>');
      }
      let count=0;
      // Expand once at build time. Both manuals get local step numbers and navigation.
      const expanded=chapters.flatMap(chapter=>{
        if (!Object.hasOwn(chapter,'include')) return [chapter];
        assert.deepEqual(Object.keys(chapter),['include']);
        assert.ok(Object.hasOwn(assemblies,chapter.include),chapter.include);
        return assemblies[chapter.include];
      });
      // A shared base from another guide stays in front of the author's own pages.
      const base=expanded.length-chapters.filter(chapter=>chapter.steps).length;
      const course=lesson.every ? [...expanded.slice(0,base),...everyPage(lesson.every,expanded.slice(base),pages,asDrawn)] : expanded;
      for (const {title,steps} of course) {
        assert.ok(steps.length,id);
        html.push('<div class="chapter"><h2>'+translations(title)+'</h2>');
        for (const {page,text,plate,parts,tray,hint} of steps) {
          const sourcePage=page ?? lesson.pageForPlate?.[plate];
          if (sourcePage!=null) assert.ok(Number.isInteger(sourcePage) && sourcePage>0 && (!pages||sourcePage<=pages),id);
          const ref=sourcePage || (pages===1 && !plate?1:0);
          for (const part of tray?.split(' ')||[]) {
            assert.match(part,/^[\da-z]+-\d+:[1-9]\d*$/,id);
            assert.ok((plate || (ref > 0 && ref <= pages)) && fs.statSync('guides/own/parts/'+part.split(':')[0]+'.webp').size>0,id);
            pictures?.add('own/parts/'+part.split(':')[0]+'.webp');
          }
          const figure=(plate?' data-plate="'+plateName(plate)+'"':'')+(tray?' data-tray="'+tray+'"':'')+(hint==null?'':' data-hint="'+hint+'"');
          if (plate) pictures?.add('assemblies/'+plate+'.png');
          const inventory=parts?'<small class="stepParts">'+escapeText(parts)+'</small>':'';
          const authored=lesson.actionLines===true;
          const lined=authored?' data-lined="yes"':'';
          html.push('<p><span class="step" data-step="'+(++count)+'" data-page="'+ref+'"'+figure+lined+'>'+translations(text,authored)+inventory+'</span></p>');
        }
        html.push('</div>');
      }
      if (pictures) {
        supplements[id].pictures=[...pictures];
        supplements[id].bytes=[...pictures].reduce((sum,file)=>sum+fs.statSync(
          (file.startsWith('own/parts/') ? 'guides/' : art+'/')+file).size,0);
      }
      html.push('</div>');
    }
  }
  for (const file of fs.readdirSync('guides/own/parts'))
    assert.ok(file.split('-')[0].replace('.webp','') in require('./lengths.json'),'Run lengths.py: '+file);
  // Optional steps come last: 1, 2 … choose their heading in `extra`.
  // Our own drawings: one picture, a parts tray and any close-ups for every step.
  const closeUps=(n,count=0)=>Array.from({length:Number(count)},(_,i)=>n+'-d'+(i ? i+1 : '')+'.webp');
  for (const [id,{credit,license,designer,boxed,extra,steps,modules}] of Object.entries(own)) {
    const input='guides/own/'+id;
    const files=['cover.webp',...steps.flatMap(({detail},i)=>[(i+1)+'.webp',...closeUps(i+1,detail)])];
    assert.deepEqual(fs.readdirSync(input).sort(),['model.json',...files].sort(),id);

    // An attachment has its own source PDF and starts at step 1 in the selector.
    // Keep one set of numbered drawings and stable references in the repository.
    const groups=new Map([[id,[]]]);
    for (const key of modules||[]) {
      const course=id+'/'+key;
      assert.ok(Object.hasOwn(urls,course) && !groups.has(course),course);
      groups.set(course,[]);
    }
    steps.forEach((step,i)=>{
      const key=modules && step.optional ? id+'/'+modules[step.optional-1] : id;
      assert.ok(groups.has(key),key);
      groups.get(key).push({...step,number:i+1});
    });
    for (const [key,rows] of groups) {
      assert.ok(rows.length,key);
      const output=art+'/own/'+key;
      fs.mkdirSync(output,{recursive:true});
      let bytes=0;
      function copy(from,to) {
        bytes+=fs.statSync(input+'/'+from).size;
        fs.copyFileSync(input+'/'+from,output+'/'+to);
      }
      // The last frame of each Educator option shows that completed assembly.
      copy(key===id ? 'cover.webp' : rows.at(-1).number+'.webp','cover.webp');
      const trays=rows.map(({parts,detail,number},i)=>{
        copy(number+'.webp',(i+1)+'.webp');
        const names=closeUps(i+1,detail);
        closeUps(number,detail).forEach((file,j)=>copy(file,names[j]));
        for (const part of parts ? parts.split(' ') : []) {
          assert.match(part,/^[\da-z]+-\d+:[1-9]\d*$/,key);
          assert.ok(fs.statSync('guides/own/parts/'+part.split(':')[0]+'.webp').size>0);
        }
        return [boxed ? '' : parts,Number(detail||0)];
      });
      supplements[key]={pages:0,bytes,credit:Array.isArray(credit) ? credit : Array(4).fill(credit),license,designer,own:trays};
      const title=key===id ? ['Build','Bygg','Сборка','Bauen'] : extra[rows[0].optional-1];
      html.push('<div id="guide-'+key+'" class="course" hidden><div class="chapter"><h2>'+translations(title)+'</h2>');
      rows.forEach(({text,optional,page=0,extraPages=[],number},i)=>{
        assert.ok(Number.isInteger(page) && page>=0,key);
        assert.ok(Array.isArray(extraPages) && extraPages.every(n=>Number.isInteger(n) && n>0 && page>0),key);
        assert.equal(new Set([page,...extraPages]).size,extraPages.length+1,key);
        const references=extraPages.length ? ' data-extra-pages="'+extraPages.join(' ')+'"' : '';
        if (!modules && optional && rows[i-1]?.optional!==optional)
          html.push('</div><div class="chapter"><h2>'+translations(extra[optional-1])+'</h2>');
        html.push('<p><span class="step" data-step="'+number+'" data-page="'+page+'"'+references+'>'+translations(text)+'</span></p>');
      });
      html.push('</div></div>');
    }
  }
  fs.cpSync('guides/own/parts',art+'/own/parts',{recursive:true});
  fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(dir+'_catalogue.qmd','```{=html}\n'+html.join('\n')+'\n```\n');
  fs.cpSync('guides/lessons/cad',art+'/cad',{recursive:true});
  return supplements;
};
