const fs = require('node:fs');
const {execFileSync} = require('node:child_process');
const yaml = require('yaml');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
module.exports = function stage(dist) {
  const get = name=>fs.readFileSync('guides/'+name,'utf8');
  const labels = yaml.parse(get('labels.yml'));
  for (const row of Object.values(labels)) assert.ok(row.length===4 && row.every(v=>typeof v==='string' && v));
  const inventory = JSON.parse(get('catalogue.json'));
  // Separately packaged builds keep their own API records but share a family card.
  const items=inventory.filter(({id})=>!fs.existsSync('guides/own/'+id+'/model.json') ||
    !JSON.parse(get('own/'+id+'/model.json')).variantOf), urls={};
  const links=require('./proprietary/links.json');
  const pending=require('./work-in-progress.json');
  const excluded=new Set([...links.map(row=>row.id), ...Object.keys(pending)]);
  for (const item of items) assert.ok(!excluded.has(item.id) && item.profiles.length, item.id);
  require('./proprietary/page.cjs')(dist, links, pending);
  for (const item of items) {
    if (item.youtube) {
      assert.match(item.youtube,/^https:\/\/www\.youtube\.com\/watch\?v=[a-zA-Z0-9_-]{11}$/);
      assert.notEqual(item.kind,'video');
    }
    urls[item.id]=item.url;
    // Each TRACK3R tool has a complete guide of its own, from the same LEGO source.
    if (item.id==='track3r') for (const profile of item.profiles.filter(p=>p.id!==item.id)) {
      profile.guide=profile.id;
      urls[profile.id]=item.url;
    }
    for (const [part,url] of Object.entries(item.modules||{})) urls[item.id+'/'+part]=url;
  }
  for (const url of Object.values(urls)) assert.equal(new URL(url).protocol,'https:');
  // Our own models have no page elsewhere, so they stay out of the index of sources.
  const own=Object.fromEntries(fs.readdirSync('guides/own').filter(id=>id!=='parts').sort().map(id=>
    [id,JSON.parse(get('own/'+id+'/model.json'))]));
  // The attachments of a robot stand in the order of their steps.
  for (const item of items) {
    const order=own[item.id]?.modules;
    if (order) item.modules=Object.fromEntries(Object.entries(item.modules).sort(([a],[b])=>order.indexOf(a)-order.indexOf(b)));
  }
  for (const [id,{name,kit,lesson,ports,optional,designer,variantOf}] of Object.entries(own).sort(([,a],[,b])=>Number(!!a.variantOf)-Number(!!b.variantOf))) {
    // A version of another robot with its own drawings. It shares that robot's card, summary and projects.
    if (variantOf) {
      const item=items.find(item=>item.id===variantOf);
      assert.ok(item && !Object.hasOwn(urls,id),id);
      const profile=inventory.find(row=>row.id===id)?.profiles.find(p=>p.id===id);
      assert.ok(profile,id);
      assert.deepEqual(profile.ports,ports,id);
      assert.equal(profile.optional,optional,id);
      assert.equal(profile.lesson,lesson,id);
      item.profiles.push({...profile,guide:id});
      continue;
    }
    // Our drawings of a robot from the catalogue. Its designer, ports and link stay as they are there.
    if (designer) {
      assert.ok(items.some(item=>item.id===id),id);
      continue;
    }
    // A design of ours in the catalogue links the robot that inspired it. Its profile comes from there.
    const listed=items.find(item=>item.id===id);
    if (listed) {
      const [profile,...others]=listed.profiles;
      assert.ok(listed.kind==='ownModel' && !others.length,id);
      assert.deepEqual([profile.name,String(profile.kit),profile.lesson,profile.ports,profile.optional],[name,kit,lesson,ports,optional],id);
      continue;
    }
    assert.ok(/^[a-z][a-z-]+$/.test(id) && !Object.hasOwn(urls,id),id);
    items.push({id,group:'Brick Studio',author:'Brick Studio',kind:'ownModel',own:true,
      profiles:[{id,name,kit,lesson,ports,optional}]});
  }
  // Render the guide content once. Quarto embeds each sheet once for offline use.
  const python = ['../.venv/Scripts/python.exe','../.venv/bin/python'].find(s=>fs.existsSync(s))
    || (process.platform==='win32' ? 'python' : 'python3');
  const dir = '../build/quarto-guides/';
  const supplements = require('./catalogue.cjs')(get,urls,dir,dist,excluded,own);
  execFileSync(python,['-I','../classroom/quarto_build.py'],{stdio:'inherit'});
  const html = fs.readFileSync(dir+'guides.html','utf8');
  const parts = html.match(/^([\s\S]*?)<\/head>\s*<body>([\s\S]*?)<\/body>\s*<\/html>\s*$/);
  assert.ok(parts, 'Unexpected Quarto layout');
  assert.ok(! /<(?:script|link|img)\b[^>]*\s(?:src|href)="(?!data:)/i.test(html), "The guide must be self-contained");
  const courses = [...parts[2].matchAll(/<div id="guide-([\w\/-]+)" class="course"/g)].map(m=>m[1]);
  assert.ok(courses.length && new Set(courses).size===courses.length);
  assert.deepEqual(courses.sort(),Object.keys(urls).filter(id=>!supplements[id]?.sourceOnly).concat(Object.keys(own).filter(id=>!Object.hasOwn(urls,id))).sort());
  const pieces=require('./cad/step-parts.json'), details={};
  for (const id of Object.keys(pieces)) {
    for (const [n,views] of Object.entries(require('./cad/plates.json')[id].details))
      details[id+'-'+n]=Math.max(1,views.length-1);
  }
  execFileSync(process.execPath,['guides/cad/inventory.cjs','--check'],{stdio:'inherit'});
  const models=require('./cad/models.json');
  for (const [id,[,,folder,sequence=['']]] of Object.entries(models)) {
    if (!folder) continue;
    for (const suffix of sequence) {
      const src='guides/lessons/cad-'+folder+'/'+id+suffix+'.png';
      assert.ok(fs.statSync(src).size>0);
      fs.copyFileSync(src,dist+'/illustrations/cad/'+id+suffix+'.png');
    }
  }
  const related=require('./related.json');
  for (const [id,pages] of Object.entries(related))
    for (const [page,nearby] of Object.entries(pages))
      assert.ok([+page,...nearby].every(n=>n>0 && n<=supplements[id].pages),id);
  const {pageViews,sequences,trays}=require('./cad/stage.cjs')(dist,supplements,models);
  // Each illustrated model has either a complete CAD cover or a viewport
  // onto a licensed page. Keep the original page intact in the reader.
  const covers=require('./card-pages.json');
  // Where the drawing sits on an author page with wide empty margins (crop.py). The page stays whole in the reader.
  const crops=require('./crops.json');
  for (const [id,pages] of Object.entries(crops))
    for (const [page,{size:[w,h],boxes,tag}] of Object.entries(pages))
      assert.ok(+page<=supplements[id].pages && boxes.length && boxes.concat(tag?[tag]:[]).every(([x,y,width,height])=>
        x>=0 && y>=0 && width>0 && height>0 && x+width<=w+5 && y+height<=h+5),id+' '+page);
  const posters='guides/lessons/cad-covers';
  require('./cad/credits.cjs').check(posters);
  fs.cpSync(posters,dist+'/illustrations/covers',{recursive:true});
  for (const id of Object.keys(pieces).concat(Object.keys(supplements).filter(id=>supplements[id].pages && !id.includes('/')))) {
    const cad=fs.existsSync(posters+'/'+id+'.png');
    assert.ok(cad!==!!covers[id],'Expected one catalogue picture for '+id);
    if(cad) continue;
    const [page,w,h,x,y,width,height]=covers[id];
    assert.ok(page>0 && page<=supplements[id].pages && width>0 && height>0 &&
      x>=0 && y>=0 && x+width<=w && y+height<=h,id);
  }
  // Versions that share the drawings of their robot but show themselves finished on the overview.
  const portraits=items.flatMap(item=>item.profiles.filter(p=>p.id!==item.id && !p.guide &&
    fs.existsSync(posters+'/'+p.id+'.png')).map(p=>p.id));
  // Related robots can share a challenge without copying four translations.
  const {activities,sources,pages,robots}=yaml.parse(get('lessons/projects.yml'));
  const introductions={};
  const translated=row=>Array.isArray(row) && row.length===4 && row.every(v=>typeof v==='string' && v.trim());
  const projectFields=['name','setup','task','check'];
  for (const [id,project] of Object.entries(activities)) {
    assert.deepEqual(Object.keys(project).sort(),['check','name','setup','task'],id);
    for (const field of projectFields) assert.ok(translated(project[field]),id+' '+field);
  }
  const used=new Set();
  for (const {models,summary,projects,use=[]} of robots) {
    assert.ok(translated(summary) && use.every(translated),String(models));
    assert.ok(projects.length>=3 && projects.length<=5 && new Set(projects).size===projects.length,String(models));
    for (const key of projects) {
      assert.ok(Object.hasOwn(activities,key),key);
      used.add(key);
    }
    for (let lang=0;lang<4;lang++)
      assert.equal(new Set(projects.map(k=>activities[k].name[lang])).size,projects.length,String(models));
    for (const id of models) {
      assert.ok(!introductions[id],id);
      introductions[id]={summary,projects,use};
    }
  }
  // Our own designs bring their summary and projects with their steps.
  // A separately illustrated profile can override its family's projects.
  // The reader looks these up by guide, falling back to the family id.
  const lessonIds=new Set();
  for (const {id,kind,profiles} of items) if (kind!=='ownModel') {
    assert.ok(Object.hasOwn(introductions,id),id);
    lessonIds.add(id);
    for (const {guide} of profiles) if (guide && !own[guide]) lessonIds.add(guide);
  }
  for (const id of Object.keys(introductions)) assert.ok(lessonIds.has(id),id);
  // A version of a robot can add projects of its own.
  for (const {variantOf,projects} of Object.values(own)) if (variantOf && projects) projects.forEach(key=>used.add(key));

  for (const [key,[author,url]] of Object.entries(sources)) {
    assert.ok(activities[key] && author && new URL(url).protocol==='https:',key);
  }
  for (const [key,links] of Object.entries(pages)) {
    assert.ok(activities[key] && Object.values(links).every(url=>new URL(url).protocol==='https:'),key);
  }
  for (const id of excluded) delete introductions[id];
  for (const [id,{summary,projects,use,designer,variantOf}] of Object.entries(own).sort(([,a],[,b])=>Number(!!a.variantOf)-Number(!!b.variantOf))) {
    if (designer) continue;
    if (variantOf) {
      assert.ok(use.every(translated),id);
      const selected=own[id].replaceProjects ?? [...introductions[variantOf].projects,...projects||[]];
      assert.ok(selected.every(key=>Object.hasOwn(activities,key)),id);
      selected.forEach(key=>used.add(key));
      introductions[id]={projects:selected,use};
      continue;
    }
    assert.ok(translated(summary) && use.every(translated) && projects.every(key=>Object.hasOwn(activities,key)),id);
    introductions[id]={summary,projects,use};
  }
  const needs=yaml.parse(get('lessons/needs.yml')), variants=yaml.parse(get('lessons/variants.yml'));
  const sets=Object.fromEntries(Object.entries(yaml.parse(get('lessons/sets.yml'))).map(([id,list])=>[id,list.split(' ')]));
  for (const [id,list] of Object.entries(sets))
    assert.ok(items.some(item=>item.profiles.some(p=>p.id===id)) && list.every(set=>Object.hasOwn(labels,'short-'+set)),id);
  // A card without a checked parts list shows the set number of the original guide, and the set filter knows these two.
  for (const {profiles} of items) for (const {id,kit} of profiles)
    assert.ok(sets[id] || !/^\d+$/.test(kit) || ['31313','45544'].includes(String(kit)),'Add '+id+' to sets.yml');
  const versions=items.filter(item=>item.profiles.length>1).flatMap(item=>item.profiles.map(p=>p.id));
  for (const id of versions) assert.ok(translated(variants[id]?.name) && (!variants[id].about || translated(variants[id].about)),id);
  assert.equal(Object.keys(variants).length,versions.length);
  // Bundle the small reference pictures so even a single offline guide can identify its parts.
  // The set lists may give an equivalent part another number, for example 59426 for 32209.
  const {sets:stock,same}=JSON.parse(get('part-inventory.json')), design=number=>same[number] || number;
  const holds=(kit,number)=>Object.entries(stock[kit]).some(([part,count])=>count>0 && design(part)===design(number));
  const partCards={}, partAliases={'20896':'55981'};
  for (const [stem,name] of Object.entries(yaml.parse(get('lessons/parts.yml')))) {
    const [number]=stem.split('-');
    assert.ok(/^\d+-\d+$/.test(stem) && translated(name) && !partCards[number],stem);
    const kits=['45544','31313','45560'].filter(kit=>holds(kit,number));
    const picture=fs.readFileSync('guides/own/parts/'+stem+'.webp').toString('base64');
    partCards[number]={name,kits,picture};
  }
  // Resolve the actual optional devices in the illustrated build, independently of the live brick.
  const deviceNumbers={medium:'99455',large:'95658',touch:'95648',gyro:'99380',
    color:'95650',ultrasonic:'95652',infrared:'95654'};
  for (const {profiles} of items) for (const profile of profiles) {
    profile.optionalParts={};
    for (const port of profile.optional) {
      // A device that every drawn build has is optional only for programs.
      if (profile.fitted?.includes(port)) continue;
      const device=profile.ports[port];
      const nxt=profile.kit==='NXT+EV3' && ['large','motor'].includes(device);
      const number=nxt?'53787':deviceNumbers[device];
      assert.ok(partCards[number],profile.id+' missing optional part for '+device);
      profile.optionalParts[port]=number;
    }
  }
  // What this robot can do, for its overview. A version may have a list of its own.
  const overviews=yaml.parse(get('lessons/overviews.yml'));
  for (const [id,rows] of Object.entries(overviews)) {
    assert.ok(items.some(item=>item.profiles.some(p=>p.id===id)),id);
    assert.ok(rows.length>=3 && rows.length<=4 && rows.every(translated),id+' needs three or four features');
  }
  const setNumbers=new Set([...Object.keys(stock),'9797']);
  // A short note has one string per language. Longer notes keep each row and heading together.
  const modules=items.flatMap(item=>Object.keys(item.modules||{}).map(key=>item.id+'/'+key));
  for (const [id,note] of Object.entries(needs)) {
    assert.ok(sets[id] || modules.includes(id),id);
    if (translated(note)) {
      const columns=note.map(text=>text.split('\n'));
      assert.ok(columns.every(column=>column.length===columns[0].length),id);
      needs[id]={base:columns[0].map((_,i)=>columns.map(column=>column[i]))};
    }
    const first=Object.keys(needs[id])[0];
    assert.ok(['base','sets','choose','devices'].includes(first),id+' starting equipment');
    for (const [key,rows] of Object.entries(needs[id])) {
      assert.ok(Object.hasOwn(labels,'need-'+key),id+' '+key);
      assert.ok(Array.isArray(rows) && rows.length && rows.every(translated),id+' '+key);
      for (const row of rows) for (const text of row) {
        for (const number of text.match(/\b\d{4,5}\b/g) || [])
          assert.ok(setNumbers.has(number) || partCards[partAliases[number] || number],id+' needs a picture for '+number);
        assert.doesNotMatch(text,/(?:^|[^\p{L}])(?:buy(?:ing)?|purchase|kjøp|kauf|купить|купите|покупа)/iu,id);
      }
    }
  }
  // Which batteries fit goes into every parts note of the robot, before the folded details.
  const {home:notInHome,charging,...batteries}=yaml.parse(get('lessons/batteries.yml'));
  const powered=new Set();
  for (const [kind,{text,robots}] of Object.entries(batteries)) for (const id of robots) {
    const item=items.find(entry=>entry.id===id);
    assert.ok(item && !powered.has(id) && [...text,notInHome].every(translated),id+' batteries '+kind);
    powered.add(id);
    for (const key of [id,...item.profiles.map(p=>p.id)].filter((key,i,all)=>needs[key] && all.indexOf(key)===i)) {
      const {details,...rest}=needs[key];
      const home=kind!=='aa' && (sets[key] || sets[item.profiles[0].id]).every(set=>set.startsWith('home'));
      const [first,...others]=text, own=charging[id];
      needs[key]={...rest,power:[first,...own ? [own] : [],...others,...home ? [notInHome] : []],...details && {details}};
    }
  }
  assert.ok(Object.entries(charging).every(([id,text])=>powered.has(id) && translated(text)),'Notes on charging');
  const publishedProjects = new Set(Object.values(introductions).flatMap(guide=>guide.projects));
  for (const key of Object.keys(activities)) {
    if (!publishedProjects.has(key)) {
      delete activities[key];
      delete sources[key];
      delete pages[key];
    } else {
      if (Object.hasOwn(sources,key)) urls['project/'+key]=sources[key][1];
      for (const [name,url] of Object.entries(pages[key]||{})) urls['project/'+key+'/'+name]=url;
    }
  }
  // Each version carries its own assessment, even for shared instructions.
  const status={}, reasons={};
  for (const [reason,{colour,text,models}] of Object.entries(yaml.parse(get('status.yml')))) {
    assert.ok(['green','yellow','red','white'].includes(colour) && translated(text),reason);
    reasons[reason]={colour,text};
    for (const id of models) {
      assert.ok(!status[id],'Two colours for '+id);
      status[id]=reason;
    }
  }
  const finished=id=>['green','yellow'].includes(reasons[status[id]].colour);
  const illustrated=items.flatMap(item=>[item.id,...item.profiles.flatMap(p=>p.guide||[])]).filter(id=>
    pieces[id] || supplements[id]?.pages || supplements[id]?.cover || supplements[id]?.own);
  const profileIds=items.flatMap(item=>item.profiles.map(p=>p.id));
  assert.deepEqual(Object.keys(status).sort(),profileIds.sort(),'Every version needs one status');
  for (const item of items) for (const p of item.profiles) {
    if (!illustrated.includes(p.guide || item.id)) assert.equal(status[p.id],'incomplete',p.id);
  }
  // "incomplete" says that we have only short notes. So there are no pictures of ours, and there is an original to lead to.
  for (const item of items) for (const p of item.profiles)
    assert.ok(status[p.id]!=='incomplete' || urls[item.id] && !illustrated.includes(p.guide || item.id),
      'Not only short notes, or no original guide: '+p.id);
  for (const item of items) for (const p of item.profiles)
    assert.ok(!finished(p.id) || overviews[p.id] || overviews[p.guide || item.id],'Write an overview for '+p.id);
  for (const item of items)
    assert.ok(!item.profiles.some(p=>finished(p.id)) || powered.has(item.id),'Say which batteries fit in '+item.id);
  // The catalogue: a kind for every robot, and how much work each guide is.
  const kinds=yaml.parse(get('lessons/kinds.yml')), levels={}, kindOf={};
  for (const [kind,{name,cover,robots}] of Object.entries(kinds)) {
    assert.ok(translated(name) && illustrated.includes(cover),kind);
    for (const id of robots) {
      assert.ok(!kindOf[id],'Two kinds for '+id);
      kindOf[id]=kind;
    }
    delete kinds[kind].robots;
  }
  for (const {id} of items) assert.ok(kindOf[id],'Give '+id+' a kind');
  const search={};
  for (const {words,robots} of yaml.parse(get('lessons/search.yml'))) for (const id of robots) {
    assert.ok(kindOf[id],'Unknown search robot '+id);
    search[id]=[search[id],words].filter(Boolean).join(' ');
  }
  for (const id of illustrated) {
    const guide=html.slice(html.indexOf('<div id="guide-'+id+'"')).split('<div id="guide-')[1];
    const steps=guide.match(/class="step"/g).length;
    // A page with several drawings is several steps' work.
    const drawings=Object.values(crops[id]||{}).reduce((n,page)=>n+page.boxes.length-1,0);
    const model=own[id];
    const base=model?.modules ? {steps:model.steps.filter(step=>!step.optional)} : model;
    // Drawn guides list the parts of every step. Only photos and author's pages need an estimate.
    const boxes=[...guide.matchAll(/data-tray="([^"]+)"/g)].map(m=>m[1]);
    levels[id]=require('./levels.cjs')({id,own:base,pieces:pieces[id] || (boxes.length ? boxes : null),steps,pages:steps+drawings});
  }
  // Beams and axles that show their length in the parts box (lengths.py).
  const lengths=Object.fromEntries(Object.entries(require('./lengths.json')).filter(([,size])=>size));
  // One tap saves every module and drawn version of a robot for offline use, with the card pictures that lead there.
  // Guides without a save button of their own come with the download in the catalogue.
  const offline={};
  for (const {id,modules={},profiles} of items) {
    const sections=[...new Set([id,...Object.keys(modules).map(key=>id+'/'+key),...profiles.flatMap(p=>p.guide||[])])];
    if (models[id] || pageViews[id] || !sections.some(section=>supplements[section]?.pictures.length)) continue;
    const files=new Set(sections.flatMap(section=>[...supplements[section]?.pictures||[],
      ...fs.existsSync(posters+'/'+section+'.png') ? ['covers/'+section+'.png'] : []]));
    offline[id]={files:[...files], bytes:[...files].reduce((sum,file)=>sum+fs.statSync(dist+'/illustrations/'+file).size,0)};
  }
  for (const guide of Object.values(supplements)) delete guide.pictures;
  // A report names the text it is about, so an old one is easy to recognise.
  const editions=Object.fromEntries([...new Set([...inventory.map(({id})=>id),...illustrated])].map(id=>[id,createHash('sha256')
    .update(html.slice(html.indexOf('<div id="guide-'+id+'"')).split('<div id="guide-')[1]).digest('hex').slice(0,7)]));
  const data = JSON.stringify({items,labels,introductions,needs,sets,variants,activities,sources,pages,supplements,pieces,details,models,related,pageViews,sequences,trays,covers,crops,status,reasons,editions,kinds,kindOf,search,levels,lengths,partCards,partAliases,offline,overviews,portraits}).replaceAll('<','\\u003c');
  const shell = get('reader.html').replace('<!--QUARTO-->',()=>parts[2])
    .replace('/*DATA*/',()=>'const {items,labels,introductions,needs,sets,variants,activities,sources,pages,supplements,pieces,details,models,related,pageViews,sequences,trays,covers,crops,status,reasons,editions,kinds,kindOf,search,levels,lengths,partCards,partAliases,offline,overviews,portraits}='+data+';')
    .replace('/*JS*/',()=>get('reader.js'));
  const page = parts[1]+'<style>'+get('reader.css')+'</style></head><body>'+shell+'</body></html>';
  fs.writeFileSync(dist+'/build.html',page);
  fs.writeFileSync(dist+'/sources.json',JSON.stringify(urls));
};
