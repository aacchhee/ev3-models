'use strict';
const el = id => document.getElementById(id);
const args = new URLSearchParams(location.search);
if (parent===window && args.get('view')==='guides') {
  const classroom=new URL('../',location.href);
  classroom.search=location.search;
  location.replace(classroom);
}
const languages = {en:'English', nb:'Norsk bokmål', ru:'Русский', de:'Deutsch'};
let savedLanguage;
try { savedLanguage=localStorage.getItem('lesson-language'); } catch {}
let locale = Object.keys(languages).indexOf(args.get('lang') || savedLanguage || (parent===window?navigator.language.split('-')[0]:'en'));
if (locale < 0) locale = 0;
const t = key => labels[key]?.[locale] || key;
const moduleName = (item,key) => item.id==='driving-base' && key==='medium' ?
  t('role-lift')+' · '+t(key) : t(key);
const profileName = profile => labels[profile.id] ? t(profile.id) : profile.name;
const embedded = parent !== window && args.has('app');
const tabbed = parent !== window && !embedded;
const root=document.documentElement;
root.classList.toggle('tabbed',tabbed);
function view(detail) {
  el('library').hidden=detail;
  el('detail').hidden=!detail;
  placeGuideNav();
}
let book, selected, version, guide, section, current = 1, image, scale = 100;
function placeGuideNav() {
  const nav=el('guideNav'), language=el('lang'), header=document.querySelector('header');
  const detail=!el('detail').hidden, width=innerWidth*100/scale;
  const fits=tabbed && detail && width>=760;
  const narrow=width<=700;
  const focused=document.activeElement;
  if (fits && nav.parentElement!==header) language.before(nav);
  if (!fits && nav.parentElement!==el('detail')) el('place').before(nav);
  const module=el('module'), moduleHome=narrow ? nav : nav.querySelector('.guideChoice');
  if (module.parentElement!==moduleHome) moduleHome.append(module);
  const tools=el('guideTabs'), languageHome=narrow && detail && !tabbed && !embedded ? tools : header;
  if (language.parentElement!==languageHome) languageHome.append(language);
  const changed=root.classList.contains('compact-guide')!==fits;
  root.classList.toggle('compact-guide',fits);
  root.classList.toggle('narrow-guide',narrow);
  if (tabbed) el('back').hidden=language.hidden=!fits;
  const zoom=el('guideZoom'), menu=el('zoomMenu'), controls=el('zoomControls');
  const home=detail && !fits && (tabbed || narrow) ? tools : tabbed && !detail ? el('results') : header;
  if (zoom.parentElement!==home) {
    zoom.open=!narrow;
    if (languageHome===tools) language.before(zoom);
    else home.append(zoom);
  }
  if (menu.hidden===narrow) {
    menu.hidden=!narrow;
    zoom.open=!narrow;
    if (focused===menu && !narrow) el('scale').focus({preventScroll:true});
    if (narrow && controls.contains(focused)) menu.focus({preventScroll:true});
  }
  if (changed) {
    // The site now hides or shows its own bar, so the next height is a new one.
    measureAgain=true;
    parent.postMessage({guide:'compact',active:fits},'*');
  }
  if (focused!==document.activeElement && focused.getClientRects().length)
    focused.focus({preventScroll:true});
}
// The address bar of a phone or tablet slides in and out and changes the window's height. The drawing keeps the
// size that fits with the bar in view, so it never jumps. Turning the device or a much taller window measures again.
let steadyWidth=0, steadyHeight=0, measureAgain=true;
const touch=matchMedia('(pointer:coarse)');
function steadyScreen() {
  const slid=innerHeight-steadyHeight;
  if (!measureAgain && touch.matches && innerWidth===steadyWidth && slid>=0 && slid<=130) return;
  if (slid) measureAgain=false;
  [steadyWidth,steadyHeight]=[innerWidth,innerHeight];
  root.style.setProperty('--screen',innerHeight+'px');
}
// Put words beside the drawing when the zoomed page is wide and low enough. Past 150 % the words
// would be too cramped there, so they go below and the drawing gets the whole width.
function placeStep() {
  steadyScreen();
  const wide=innerWidth>steadyHeight && innerWidth>=700;
  root.classList.toggle('wide',wide);
  root.classList.toggle('side',wide && scale<=150 && innerWidth*100/scale>=700);
}
window.addEventListener('resize',()=>{ placeGuideNav(); placeStep(); });
function sourceFor(key,index) {
  if (sheets.has(key)) return sheets.get(key)[index].src;
  if (supplements[key]?.pages) return 'illustrations/ev3lessons/'+key+'/'+(index+1)+'.webp';
  if (!book.file) return 'pictures/'+key+'/'+(index+1)+'.webp';
  return URL.createObjectURL(book.file.slice(...book.sections.get(key)[index],'image/webp'));
}
const guides = new Map();
for (const item of items) {
  if (item.url) guides.set(item.id,item.url);
  for (const [name,url] of Object.entries(item.modules || {})) guides.set(item.id+'/'+name,url);
}
function zoom(value) {
  scale = Math.max(100,Math.min(300,Number(value) || 100));
  // Viewport units ignore the zoom above, so drawings divide by it.
  document.documentElement.style.setProperty('--zoom',String(scale/100));
  el('scale').textContent = scale+'%';
  el('scale').setAttribute('aria-label',t('resetZoom')+' · '+scale+'%');
  el('zoomMenu').firstElementChild.textContent=scale+'%';
  el('zoomMenu').setAttribute('aria-label',t('zoom')+' · '+scale+'%');
  el('less').disabled = scale === 100;
  el('more').disabled = scale === 300;
  placeGuideNav();
  placeStep();
}
function node(tag,text) {
  const child = document.createElement(tag);
  child.textContent = text;
  return child;
}
function options(id,pairs,initial) {
  const select = el(id);
  select.replaceChildren(...pairs.map(([key,text])=>new Option(text,key)));
  if (pairs.some(([key])=>key === initial)) select.value = initial;
}
// Only the authored guide can define captions, CAD views or original sheets.
const courses = new Map(Array.from(document.querySelectorAll('#guideContent .course'),
  course=>[course.id.slice('guide-'.length),course]));
const sheets = new Map([...courses].map(([id,course])=>[id,[...course.querySelectorAll('.sheets img')]]).filter(([,images])=>images.length));
const bundled=new Map(Object.entries(supplements).filter(([,v])=>v.pages).map(([id,v])=>[id,Array(v.pages)]));
const pagesFor = key=>sheets.get(key) || bundled.get(key) || book?.sections.get(key);
const hasPictures = key=>book?.keys.has(key) || sheets.has(key) || bundled.has(key) || !!supplements[key]?.cover || !!supplements[key]?.own;
// A shared drawing can cover versions with different checks and build reports.
const colourOf=id=>reasons[status[id]].colour;
const markOf=id=>t(colourOf(id));
// The four marks, best first.
const COLOURS=['green','yellow','red','white'];
const rank=id=>-COLOURS.indexOf(colourOf(id));
// A version with only short notes of ours is built from the original guide.
const onlyNotes=()=>status[version]==='incomplete';
function versionMark(id,withText=false) {
  const mark=node('span',withText ? markOf(id) : '');
  mark.className='mark';
  mark.dataset.colour=colourOf(id);
  mark.title=reasons[status[id]].text[locale];
  if (!withText) {
    mark.setAttribute('role','img');
    mark.setAttribute('aria-label',markOf(id));
  }
  return mark;
}
const progress = new Map();
// A robot opens on its overview. Step 1 is the first thing to build.
let introducing=true;
// Captions and quantity labels stay as text even when a drawing is enlarged.
function art(src,alt='') {
  const img=node('img','');
  img.alt=alt;
  img.decoding='async';
  img.src=src;
  return img;
}
// A picture that never arrived, as offline before saving, says so in words where it would stand.
for (const area of ['drawings','portrait']) el(area).addEventListener('error',({target})=>{
  const frame=target.closest('.drawing,.sheetPreview,.portrait');
  if (!frame) return;
  // A part keeps its count and number, without a broken picture.
  if (frame.dataset.kind==='parts') { target.style.visibility='hidden'; return; }
  const words=node('span',t('unavailable'));
  words.className='missing';
  frame.lastElementChild.replaceWith(words);
},true);
function drawing(area,label,step,caption=t('step')+' '+step) {
  const button=node('button','');
  button.className='drawing';
  button.dataset.kind=label;
  const name=t(label)+' · '+caption;
  button.setAttribute('aria-label',t('magnify')+' · '+name+' '+area.textContent);
  button.setAttribute('aria-haspopup','dialog');
  button.append(node('b',t(label)),area);
  button.onclick=()=>{
    el('drawingTitle').textContent=name;
    el('detailScroll').replaceChildren(area.cloneNode(true));
    // In these plates the lengths are printed directly under the parts.
    // Enlarge the tray on the first tap when the dialog is phone-sized.
    setDetailZoom(label==='build' && !!button.closest('.boxed') && innerWidth<=480);
    el('largeDrawing').showModal();
  };
  return button;
}
function partTray(inventory,folder='cad',type='.png') {
  const list=node('span','');
  list.className='inventory';
  for (const entry of inventory.split(' ')) {
    const [id,count='1']=entry.split(':');
    const number=folder==='cad'?id.split('_')[0].replace(/[gwrd]$/,''):id.split('-')[0];
    // A cable is chosen by its length, not by its part number.
    const cable={55804:20,11145:25,11146:35,11147:50}[number];
    const part=id.startsWith('933c01_')?t('plug'):cable ? cable+' '+t('cm') : number;
    const item=node('span','');
    item.append(art('illustrations/'+folder+'/'+id+type),node('strong',count+'× '),node('small',part));
    // As in LEGO's parts overview: how long a beam or axle is stands in a small square.
    if (lengths[number]) {
      const size=node('span',lengths[number]);
      size.className='length';
      size.title=t('length');
      item.append(size);
    }
    list.append(item);
  }
  return list;
}
function assembly(step) {
  const n=step.dataset.step, key=section+'-'+n;
  const views=[];
  const path='illustrations/cad/';
  const inventory=pieces[section][n-1];
  if(inventory) views.push(drawing(partTray(inventory),'parts',n));
  const count=details[key] || 0;
  if (count) {
    const strip=node('span','');
    strip.className='insets';
    for(let i=1;i<=count;i++){
      const pane=node('span','');
      if (count>1) pane.append(node('strong',String(i)));
      pane.append(art(path+key+'-d'+i+'.png',t('detail')+' '+i));
      strip.append(pane);
    }
    views.push(drawing(strip,'detail',n));
  }
  const view=art(path+key+'.png',t('build')+' '+n);
  view.className='plate';
  views.push(drawing(view,'build',n));
  return views;
}
// Our own drawings have a parts tray, sometimes close-ups, and the build.
const closeUps=(path,count)=>Array.from({length:count},(_,i)=>path+'-d'+(i ? i+1 : '')+'.webp');
function ownAssembly(local,n) {
  const [parts,detail]=supplements[section].own[local-1], path='illustrations/own/'+section+'/'+local;
  const views=parts ? [drawing(partTray(parts,'own/parts','.webp'),'parts',n)] : [];
  if (detail===1) views.push(drawing(plateView(closeUps(path,1)[0],t('detail')+' '+n),'detail',n));
  else if (detail) {
    const strip=node('span','');
    strip.className='insets';
    closeUps(path,detail).forEach((src,i)=>{
      const pane=node('span','');
      pane.append(node('strong',String(i+1)),art(src,t('detail')+' '+(i+1)));
      strip.append(pane);
    });
    views.push(drawing(strip,'detail',n));
  }
  views.push(drawing(plateView(path+'.webp',t('build')+' '+n),'build',n));
  return views;
}
function plateView(src,alt) {
  const view=art(src,alt);
  view.className='plate';
  return view;
}
function pageDrawing(number){
  const [file,kind,source]=pageViews[section][number];
  const label=t('page')+' '+(source||number);
  const view=art('illustrations/cad/'+file+'.png',t(kind)+' · '+label);
  view.className='plate';
  const button=drawing(view,kind,number,label);
  if(source) button.firstChild.textContent+=' · '+label;
  return button;
}
const frameUrl=(id,n)=>'illustrations/sequences/'+id+'-s'+n+'.png';
function showFrame(index,n,step,overview,last,{drawings,frameHint,summaryView}){
  const name='LXF '+(section==='flipper-sumo'?'2.':'')+n;
  const nested=n.includes('.');
  const join=sequences[section][index].includes(n+'.1');
  const view=art(frameUrl(section,n),name);
  view.className='plate';
  const parts=trays[section][n];
  const hint=nested?t('moduleView'):join?t('fitModule'):'';
  const label=frameHint;
  label.hidden=false;
  label.textContent=[hint,parts?.includes('933c01_')?t('wiringAdvice'):t('added')].filter(Boolean).join(' ');
  // The group caption refers to the original step numbers. Keep it with
  // the stage picture, and keep final wiring advice visible on the last step.
  if (step.parentElement) step.parentElement.hidden=!last;
  const summary=summaryView;
  summary.hidden=false;
  summary.textContent=t('summaryView');
  summary.onclick=()=>{
    el('drawingTitle').textContent=t('summaryView');
    const caption=step.querySelector('span:not([hidden])').textContent;
    el('detailScroll').replaceChildren(node('p',caption),overview);
    setDetailZoom(false);
    el('largeDrawing').showModal();
  };
  if(parts) drawings.append(drawing(partTray(parts),'parts',n,name));
  const assembly=drawing(view,nested?'detail':'build',n,name);
  assembly.firstChild.textContent+=' · '+name;
  drawings.append(assembly);
}
// A variant with its own drawings can share its parent's original instructions.
function sourceId() {
  return guides.has(section) ? section : selected.id;
}
function sourceLink(page,extraPages,credits=el('attribution')) {
  const source=guides.get(sourceId());
  const link=credits.querySelector('#link');
  const pages=credits.querySelector('#sourcePages');
  pages.replaceChildren();
  link.hidden=!source;
  if (!source) {
    link.removeAttribute('href');
    return;
  }
  const url=new URL(source);
  if (!args.has('native') && page && /\.pdf$/i.test(url.pathname)) url.hash='page='+page;
  link.href=url.href;
  // A single assembly can span several sheets of the original manual.
  if (extraPages) for (const n of [page,...extraPages.split(' ')]) {
    const label=t('page')+' '+n;
    pages.append(' · ');
    if (args.has('native')) pages.append(label);
    else {
      url.hash='page='+n;
      const ref=node('a',label);
      ref.href=url.href;
      ref.target='_blank';
      ref.rel='noopener noreferrer';
      pages.append(ref);
    }
  }
}
function companionPage(page,open,button) {
  const available=page>0 && page<=pagesFor(section)?.length;
  // Unnumbered external sources already open from the credit below.
  if (!page && !available) {
    button.hidden=true;
    return [];
  }
  button.textContent=available ? t('fullPage')+' '+page : t(selected.kind==='pages' ? 'pdf':'link')+(page?' · '+t('page')+' '+page:'');
  button.onclick=available ? open : ()=>el('link').click();
  if (!available) return [];
  const thumb=node('button','');
  thumb.className='sheetPreview';
  const picture=art(sourceFor(section,page-1),t('page')+' '+page);
  const view=crops[section]?.[page];
  if (view) {
    const {size:[w,h],boxes,tag,paper}=view;
    // Empty margins make way for the drawing. A page of six small drawings becomes six windows.
    const frame=node('span','');
    frame.className='panes'+(boxes.length>1?' many':'');
    frame.style.setProperty('--across',Math.min(boxes.length,3));
    frame.style.setProperty('--down',Math.ceil(boxes.length/3));
    frame.style.setProperty('--rows',boxes.length>3 ? Math.ceil(boxes.length/2) : boxes.length);
    frame.append(...boxes.map((box,i)=>cutout(i ? art(picture.src) : picture,w,h,box)));
    if (tag) {
      // The step number and parts stand beside the drawing, and are covered where they were.
      const [[x,y,width,height]]=boxes, cover=node('i','');
      cover.style.cssText=`left:${100*(tag[0]-x)/width}%;top:${100*(tag[1]-y)/height}%;width:${100*tag[2]/width}%;height:${100*tag[3]/height}%;background:${paper}`;
      frame.lastChild.append(cover);
      const label=cutout(art(picture.src),w,h,tag);
      label.classList.add('tag');
      frame.prepend(label);
      frame.classList.add('split');
      frame.style.background=paper;
    }
    thumb.append(frame);
  } else thumb.append(picture);
  thumb.onclick=open;
  return [thumb];
}
function clearPreview(){
  const pic=el('drawings').querySelector('.sheetPreview img');
  if (pic?.src.startsWith('blob:')) URL.revokeObjectURL(pic.src);
  el('drawings').replaceChildren();
}
function setDetailZoom(big) {
  el('detailScroll').classList.toggle('big',big);
  el('fitDetail').textContent=t(big?'fit':'magnify');
  el('detailScroll').scrollTo(0,0);
}
el('fitDetail').onclick=()=>setDetailZoom(!el('detailScroll').classList.contains('big'));
el('closeDetail').onclick=()=>el('largeDrawing').close();
const megabytes=bytes=>(bytes/1e6).toLocaleString(document.documentElement.lang,{maximumFractionDigits:1})+' MB';
// Whether the offline cache holds all these files. A new version of the site empties the old cache,
// so this is read from the cache itself and not noted anywhere.
async function stored(files) {
  const worker=navigator.serviceWorker.controller;
  if (worker.state!=='activated') await new Promise(done=>worker.addEventListener('statechange',done,{once:true}));
  const have=new Set();
  for (const name of await caches.keys())
    for (const request of await (await caches.open(name)).keys()) have.add(request.url);
  return worker===navigator.serviceWorker.controller && files.every(file=>have.has(new URL(file,location.href).href));
}
let resourceState='downloadGuides', resourceBytes=0;
function updateResourceButton() {
  const button=el('downloadGuides');
  button.hidden=!tabbed || !navigator.serviceWorker?.controller;
  button.disabled=resourceState==='downloadingGuides' || resourceState==='guidesReady';
  button.textContent=t(resourceState)+(resourceState==='downloadGuides' && resourceBytes ? ' · '+megabytes(resourceBytes) : '');
}
// The button says how much it fetches, or that everything is here already.
async function readResources() {
  if (!tabbed || !navigator.serviceWorker?.controller) return;
  const files=await (await fetch('guide-resources.json')).json();
  const size=await fetch('guide-resources-size.json');
  if (size.ok) resourceBytes=await size.json();
  if (await stored(files) && resourceState==='downloadGuides') resourceState='guidesReady';
  updateResourceButton();
}
el('downloadGuides').onclick=async()=>{
  const controller=navigator.serviceWorker.controller;
  resourceState='downloadingGuides';
  updateResourceButton();
  try {
    const response=await fetch('guide-resources.json');
    if (!response.ok) throw Error();
    const files=await response.json();
    for (let i=0;i<files.length;i+=8) {
      if (controller!==navigator.serviceWorker.controller) return;
      await Promise.all(files.slice(i,i+8).map(async file=>{
        const url=new URL(file,location.href);
        const picture=await fetch(url);
        if (!picture.ok || !(await caches.match(url.href))) throw Error();
        await picture.arrayBuffer();
      }));
    }
    if (controller!==navigator.serviceWorker.controller) return;
    resourceState='guidesReady';
  } catch {
    if (controller!==navigator.serviceWorker.controller) return;
    resourceState='retryPictures';
  }
  updateResourceButton();
};
// On Pages the service worker stores each requested page. A teacher can
// also prepare a whole robot, with every module and version, before class.
const downloads=new Map();
function downloadControl() {
  const button=el('savePictures'),robot=offline[selected?.id];
  button.hidden=!robot || !tabbed || !navigator.serviceWorker?.controller;
  if (button.hidden) return;
  const id=selected.id,state=downloads.get(id);
  // An earlier visit may have saved them all.
  if (!state) stored(robot.files.map(file=>'illustrations/'+file)).then(all=>{
    if (!all || downloads.has(id)) return;
    downloads.set(id,{done:true});
    if (selected?.id===id) downloadControl();
  }).catch(()=>{});
  button.disabled=!!state && !state.failed;
  button.textContent=state?.done ? t('ready')+' ✓' :
    state?.failed ? t('retryPictures') : state ? state.count+' / '+robot.files.length :
      t('savePictures')+' · '+megabytes(robot.bytes);
}
el('savePictures').onclick=async()=>{
  const controller=navigator.serviceWorker.controller;
  const id=selected.id,state={count:0};
  downloads.set(id,state);
  downloadControl();
  try {
    for(const file of offline[id].files) {
      if (controller!==navigator.serviceWorker.controller) return;
      const url=new URL('illustrations/'+file,location.href);
      const response=await fetch(url);
      if (!response.ok || !(await caches.match(url.href))) throw Error();
      await response.arrayBuffer();
      state.count++;
      if(selected?.id===id) downloadControl();
    }
    if (controller!==navigator.serviceWorker.controller) return;
    state.done=true;
  } catch { state.failed=true; }
  if(selected?.id===id) downloadControl();
};
if (tabbed) navigator.serviceWorker?.addEventListener('controllerchange',()=>{
  downloads.clear();
  resourceState='downloadGuides';
  updateResourceButton();
  readResources().catch(()=>{});
  downloadControl();
});
// Printing gives a clean sheet of the step, or of the original page being read. It is composed
// only while the browser prints, so the screen layout, the zoom and the site around it play no part.
function paper(element) {
  const copy=element.cloneNode(true);
  for (const item of [copy,...copy.querySelectorAll('[id]')]) item.removeAttribute('id');
  for (const button of copy.querySelectorAll('button')) button.replaceWith(button.textContent);
  // Paper can't be tapped, so a link is plain words with its address, on a line of their own.
  for (const link of copy.querySelectorAll('a')) link.replaceWith(box('printLink',link.textContent+' ('+link.href+')'));
  for (const picture of copy.querySelectorAll('img')) {
    picture.loading='eager';
    picture.decoding='sync';
  }
  return copy;
}
function box(name,...content) {
  const part=node('div','');
  part.className=name;
  part.append(...content.filter(Boolean));
  return part;
}
function printCredits(source) {
  const credits=el('attribution').cloneNode(true);
  if (source) sourceLink(Number(source.page),source.extraPages,credits);
  // Keep the selected model's program directory. paper() prints its URL.
  for (const extra of credits.querySelectorAll('#videoLink,[hidden]')) extra.remove();
  const directory=credits.querySelector('#modelDirectory');
  if (directory) directory.textContent=directory.textContent.trim();
  // Page numbers belong to the source named before them. Separators would be left alone on their lines.
  for (const link of credits.querySelectorAll('#sourcePages a')) link.replaceWith(link.textContent);
  for (const text of credits.querySelectorAll('#plateSource,#changes'))
    for (const part of text.childNodes) part.textContent=part.textContent.replace(/^[\s.·]+/,'');
  return box('printCredits',paper(credits));
}
function printSheet() {
  releasePages(el('printSheet'));
  const paging=!el('reader').hidden;
  const about=!el('about').hidden;
  if (el('detail').hidden || el('instructions').hidden || !paging && !about && el('workshop').hidden) return;
  const sheet=printLeaf({about,paging});
  sheet.id='printSheet';
  document.body.append(sheet);
}
// The same sheet is used for a single step and for each page of a guide.
function printLeaf({about,paging,position=el('stepNumber').selectedIndex,step,
                    drawings=el('drawings'),frameHint=el('frameHint')}) {
  const module=el('module'), steps=el('stepNumber');
  // On the screen the mark of a guide stands beside its name. A printed step or page gets it in the head, the overview
  // with its facts. The warning of a guide that is not checked goes on both.
  const head=box('printHead',
    node('h1',el('title').textContent+(module.hidden ? '' : ' · '+module.selectedOptions[0].text)),
    !about && versionMark(version,true),
    node('b',about ? t('about') : paging ? t('page')+' '+current+' / '+pagesFor(section).length : steps.options[position].text));
  const warning=!el('unchecked').hidden && paper(el('unchecked'));
  if (warning) warning.className='warning';
  const figure=box('printFigure'), words=box('printWords');
  if (about) {
    const [picture]=el('portrait').children;
    if (picture) figure.append(box('printPicture',paper(picture.firstElementChild)));
    const facts=paper(el('facts'));
    words.append(paper(el('summary')),facts);
    if (warning) {
      facts.append(versionMark(version,true));
      words.append(warning);
    }
    if (!el('shortNotes').hidden) words.append(paper(el('shortNotes')));
    if (!el('abilities').hidden) words.append(box('',...paper(el('abilities')).children));
    if (!el('needs').hidden) {
      const needs=paper(el('needs'));
      for (const fold of needs.querySelectorAll('details')) fold.open=true;
      words.append(box('printNotes',...needs.children));
    }
  }
  else if (paging) figure.append(box('printPicture',paper(el('picture'))));
  else {
    // Our drawing of the build, else the author's page, else a close-up. The parts box stands above it.
    const views=[...drawings.querySelectorAll('.drawing,.sheetPreview')];
    const main=views.find(v=>['build','reference'].includes(v.dataset.kind)) ||
      views.find(v=>v.classList.contains('sheetPreview')) || views.find(v=>v.dataset.kind!=='parts');
    const close=views.filter(v=>v!==main && v.dataset.kind==='detail').map(v=>paper(v.lastElementChild));
    // A boxed drawing prints its parts itself.
    const tray=!el('workshop').classList.contains('boxed') && views.find(v=>v.dataset.kind==='parts');
    if (tray) figure.append(box('printParts',paper(tray.lastElementChild)));
    if (main) figure.append(box('printPicture',paper(main.lastElementChild)));
    if (close.length) figure.append(box('printDetails',...close));
    const chapter=step?.chapter || el('guideContent').querySelector('.course:not([hidden]) .chapter:not([hidden])');
    const caption=step?.caption || chapter.querySelector('p:not([hidden]) .step');
    words.append(box('printText',...[chapter.querySelector('h2'),caption,!frameHint.hidden && frameHint]
      .map(part=>part && paper(part))));
  }
  // The final displayed sheet includes service steps, just like the Build tab.
  const last=paging ? current===pagesFor(section).length : !about && position===steps.options.length-1;
  if (last && !el('guideWiring').hidden)
    words.append(box('printPorts',node('h2',el('wiring').textContent),paper(el('ports'))));
  return box('printLeaf',head,!about && warning,box('printMain',figure,words),printCredits(step?.caption.dataset));
}
let readAt=0;
// Sheet 0 is the overview. The other entries follow the reader's actual
// route, including substeps, module numbering and battery instructions.
function openPrintOptions(render) {
  const dialog=el('printOptions'), from=el('printFrom'), to=el('printTo');
  const prepare=el('preparePrint'), status=el('printStatus');
  const rows=[[0,t('about')],...Array.from(el('stepNumber').options,(option,i)=>[i+1,option.text])];
  el('printTitle').textContent=el('printGuide').textContent.trim();
  for (const id of ['printHelp','cancelPrint','preparePrint']) el(id).textContent=t(id);
  for (const select of [from,to]) {
    select.parentElement.querySelector('span').textContent=t(select.id);
    options(select.id,rows,select===from ? 0 : rows.length-1);
  }
  function update() {
    from.disabled=to.disabled=prepare.disabled=false;
    if (from.selectedIndex>to.selectedIndex) {
      if (this===to) from.selectedIndex=to.selectedIndex;
      else to.selectedIndex=from.selectedIndex;
    }
    status.textContent=t('printCount').replace('#',to.selectedIndex-from.selectedIndex+1);
  }
  from.onchange=to.onchange=update;
  update();
  let cancelled=false;
  el('cancelPrint').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>{
    cancelled=true;
    if (!dialog.open) prepare.onclick=null;
  },{once:true});
  prepare.onclick=async()=>{
    const first=from.selectedIndex, end=to.selectedIndex+1;
    from.disabled=to.disabled=prepare.disabled=true;
    const pages=box('printBook');
    pages.id='printSheet';
    try {
      // Bound concurrent picture loads and give Cancel a turn between batches.
      for (let i=first;i<end;i+=6) {
        status.textContent=t('printPreparing')+' · '+(i-first)+' / '+(end-first);
        await new Promise(resolve=>setTimeout(resolve,0));
        if (cancelled || !dialog.open) return;
        const batch=[];
        for (let j=i;j<Math.min(i+6,end);j++) {
          const leaf=render(j-1);
          pages.append(leaf);
          if (leaf.querySelector('.missing')) throw new Error('Missing drawing');
          for (const img of leaf.querySelectorAll('img')) {
            img.loading='eager';
            batch.push(img);
          }
        }
        let timeout;
        try {
          await Promise.race([Promise.all(batch.map(img=>img.decode())),new Promise((_,fail)=>{timeout=setTimeout(fail,30000);})]);
        } finally {
          clearTimeout(timeout);
        }
      }
      if (cancelled || !dialog.open) return;
      releasePages(el('printSheet'));
      document.body.append(pages);
      dialog.close();
      window.print();
    } catch {
      pages.remove();
      if (!cancelled && dialog.open) {
        update();
        status.textContent=t('printMissing');
      }
    } finally {
      if (!pages.isConnected) releasePages(pages);
    }
  };
  dialog.showModal();
}
function releasePages(pages) {
  if (pages?.classList.contains('printBook')) {
    for (const img of pages.querySelectorAll('.printFigure img')) {
      if (img.src.startsWith('blob:') && img.src!==el('portrait').querySelector('img')?.src)
        URL.revokeObjectURL(img.src);
    }
  }
  pages?.remove();
}
window.addEventListener('beforeprint',()=>{
  readAt=scrollY;
  if (!el('printSheet')?.classList.contains('printBook')) printSheet();
});
window.addEventListener('afterprint',()=>{
  releasePages(el('printSheet'));
  scrollTo(0,readAt);
});
// The button prints the guide alone, without the site around its frame. It waits for the pictures on the sheet
// only, because a hidden one may never load. A picture that does not arrive holds it for a few seconds at most.
for (const id of ['printStep','printPage']) el(id).onclick=async()=>{
  printSheet();
  const pictures=Array.from(el('printSheet')?.querySelectorAll('img') || [],img=>img.decode().catch(()=>{}));
  await Promise.race([Promise.all(pictures),new Promise(done=>setTimeout(done,4000))]);
  window.print();
};
function revealChapter() {
  const strip=el('chapters'), active=strip.querySelector('[aria-current]');
  if (!active || strip.scrollWidth<=strip.clientWidth) return;
  const view=strip.getBoundingClientRect(), chapter=active.getBoundingClientRect();
  if (chapter.left<view.left) strip.scrollLeft+=chapter.left-view.left;
  else if (chapter.right>view.right) strip.scrollLeft+=chapter.right-view.right;
}
// A font, zoom or orientation change can narrow the strip after the selection.
const chapterSize=new ResizeObserver(revealChapter);
chapterSize.observe(el('chapters'));
// A step with several actions reads as numbered lines. The English text tells which sentences are actions.
// A remark or a warning stays on the line of the action before it, and remarks before the first action stay on top.
const doing='Add|Adapt|Align|Assemble|Attach|Bend|Brace|Bridge|Bring|Build|Carry|Centre|Check|Clip|Close|Compare|Complete|Confirm|Connect|Copy|Drop|Extend|Fasten|Feed|Fit|Fix|Fold|Follow|Gather|Guide|Hang|Hold|Hook|Insert|Install|Join|Lay|Lead|Lift|Line|Lock|Look|Loop|Lower|Make|Mark|Mesh|Mirror|Mount|Move|Open|Pass|Pin|Place|Plug|Point|Prepare|Press|Pull|Push|Put|Raise|Remove|Rest|Return|Roll|Rotate|Route|Run|Screw|Seat|Secure|Set|Slide|Slip|Snap|Spread|Stack|Stand|Start|Straddle|Stretch|Support|Swing|Take|Test|Thread|Tie|Tilt|Trace|Trap|Tuck|Turn|Unplug|Wrap';
const action=new RegExp('^(?:(?:Now|Then|First|Finally|Next|Again|Later|Once more),? )?(?:'+doing+'|'+doing.toLowerCase()+')\\b(?! (?:motor|side|end|hole|pin|beam|axle)\\b)|^(?:Work (?:on|at) |Do (?:the same|it|this) |Now the )');
const actionLater=new RegExp('^(?:On|In|At|From|For|To|With|Under|Below|Above|Behind|Beside|Before|After|Inside|Outside|Near|When|If|Between|Seen)\\b[^.]*?(?:, | side )(?:then )?(?:'+doing.toLowerCase()+')\\b');
const actionAfterColon=new RegExp('^[^.:]{1,40}: (?:'+doing.toLowerCase()+')\\b');
const sentences=text=>text.trim().split(/(?<=[.!?…])\s+(?=[^a-zа-яæøåäöü])/);
// Gives the start of each line. One action needs no number; when it comes with much explanation, each sentence is a bullet.
function lines(text) {
  const all=sentences(text), starts=all.flatMap((sentence,i)=>[action,actionLater,actionAfterColon].some(form=>form.test(sentence)) ? i : []);
  if (starts.length>1) return {count:all.length,starts,numbered:true};
  return text.length>200 && all.length>2 ? {count:all.length,starts:all.map((_,i)=>i),numbered:false} : null;
}
function numberLines(step) {
  if (step.dataset.lined) return;
  step.dataset.lined='yes';
  const spans=[...step.querySelectorAll(':scope>span[lang]')], english=spans.find(span=>span.lang==='en');
  const plan=english && lines(english.textContent);
  const show=(span,before,texts,numbered)=>{
    const list=node('span','');
    list.setAttribute('role','list');
    list.className=numbered ? 'lines numbered' : 'lines';
    list.append(...texts.flatMap((text,i)=>{
      const row=node('span',text);
      row.className='line';
      row.setAttribute('role','listitem');
      return i ? [' ',row] : [row];
    }));
    span.replaceChildren(...(before ? [before+' '] : []),list);
  };
  for (const span of spans) {
    // Line breaks in the text itself are the author's own lines.
    if (span.querySelector(':scope>br')) {
      show(span,'',[...span.childNodes].filter(part=>part.nodeType===3).map(part=>part.textContent.trim()),true);
      continue;
    }
    if (!plan || span.children.length) continue;
    const all=sentences(span.textContent);
    // Where a translation has other sentence breaks, each of its sentences gets a line.
    const starts=all.length===plan.count ? plan.starts : all.map((_,i)=>i);
    if (starts.length<2) continue;
    show(span,all.slice(0,starts[0]).join(' '),starts.map((from,i)=>all.slice(from,starts[i+1]).join(' ')),plan.numbered);
  }
}
function showCredits(course) {
  const info=supplements[section];
  sourceLink();
  const link=el('link');
  const redrawn=models[section]||pageViews[section];
  const hasPlates=!!course?.querySelector('[data-plate]');
  const shareAlike=info?.license==='https://creativecommons.org/licenses/by-sa/4.0/';
  // Licensed adaptations supply copyright and translated changes in their own credits.
  const legoDesigner=info?.designer && info.license!=='https://creativecommons.org/licenses/by-nc-sa/4.0/';
  let credit;
  if (!course) credit=selected.author || selected.group;
  else if (shareAlike) credit=info.credit[locale];
  else if (legoDesigner) credit=info.designer+' · LEGO · '+t('redrawnGuide');
  else if (info?.own && !info.license) credit=t('ownCredit');
  else credit=info ? info.credit[locale].replace(/ · CC BY-NC-SA 4\.0(?= · |$)/,'') : t('credits');

  // Copyright ends the original byline. Changes to the guide stay outside the link.
  let byline=credit;
  if (shareAlike) byline=credit.split('. ')[0];
  else if (legoDesigner) byline=info.designer+' · LEGO';
  else if (credit.includes('©')) byline=credit.match(/^.*?©[^·]+/u)[0].trimEnd();
  else if (info?.designer || selected.kind==='video') byline=credit.split('. ')[0];
  el('creditText').textContent=link.hidden ? credit : '';
  link.textContent=link.hidden ? '' : byline;
  link.title=t(selected.kind==='model' ? 'model' : 'originalVersion');
  // Only a regular link. No player, thumbnails or requests to the video host.
  const video=el('videoLink');
  const demonstrator={'driving-base':'Brick UP','color-sorter':'Brick UP','gyro-boy':'Laurens Valk'}[selected.id];
  video.textContent=demonstrator ? t('originalVersion')+' · '+demonstrator+' (YouTube)' : 'YouTube';
  video.hidden=!selected.youtube || guide!==selected.id;
  if (video.hidden) video.removeAttribute('href');
  else video.href=selected.youtube;
  if (['robot-arm','cor3'].includes(guide)) video.textContent='YouTube · '+t('originalVersion');
  const changes=link.hidden ? '' : credit.slice(byline.length);
  const rover=['discovery','enterprise','endeavour','droidbot-2'].includes(section);
  const mechanism=['robot-arm','cor3','quadcopter'].includes(guide);
  const addCredit=(redrawn||hasPlates) && (mechanism || !(rover ? credit.includes('LDraw.org') : credit.includes('LDraw')));
  const redrawLabel=mechanism && info?.redrawn ? 'modelRedraw' : rover ? 'roverRedraw' : 'redraw';
  el('changes').textContent=changes+(addCredit ? ' · '+t(redrawLabel) : '');
  const armDrawing=guide==='robot-arm' && !!info?.redrawn;
  el('drawingTerms').hidden=!armDrawing && (!info?.own || !!info.license);
  el('drawingTerms').href=armDrawing ? 'https://creativecommons.org/licenses/by-sa/4.0/'
                                     : 'https://github.com/aacchhee/ev3-models/blob/main/DRAWINGS.md';
  el('licence').hidden=!course || !!info && !info.license && !info.own;
  el('licence').href=shareAlike ? info.license : info?.own && !info.license ? 'https://library.ldraw.org/documentation/licenses-and-legal/legal-information' : 'https://creativecommons.org/licenses/by-nc-sa/4.0/';
  el('licence').textContent=shareAlike ? 'CC BY-SA 4.0' : info?.own && !info.license ? 'LDraw.org ↗' : 'CC BY-NC-SA 4.0';
  el('plateSource').hidden=!hasPlates || !['track3r','wytch3'].includes(selected.id);
  el('cadSources').hidden=!models[section];
  if (models[section]) {
    el('description').href='https://ev3lessons.com/en/RobotDesigns.html#panel'+models[section][0];
    el('originalPicture').href='https://ev3lessons.com/RobotDesigns/images/'+models[section][1];
  }
  el('description').textContent=t('description');
  el('originalPicture').textContent=t('originalPicture');
  // Our drawings use LDraw parts. Guides with only the author's pages name just the author.
  el('illustrator').hidden=!el('credits').textContent.includes('LDraw');
  el('illustrator').textContent=t('illustrator');
}
function showCourse() {
  const course = courses.get(section);
  if (el('printOptions').open) el('printOptions').close();
  downloadControl();
  el('workshop').hidden = !course;
  el('toSteps').hidden = !course;
  showCredits(course);
  askForReport();
  if (!course) return;
  // Translate a step only when it is shown. Chapter names also appear in the navigation.
  for (const item of courses.values()) {
    const hide=item!==course;
    if (item.hidden!==hide) item.hidden=hide;
  }
  const info=supplements[section];
  el('workshop').classList.toggle('boxed',!!info?.boxed);
  el('workshop').classList.toggle('actionLines',!!info?.redrawn);
  // Our own drawings share the screen with close-ups and parts lists. An author's page has it to itself.
  el('workshop').classList.toggle('shared',!!(info?.own || pieces[section] || course.querySelector('[data-tray]')));
  // pages.json lists the guides where drawings of ours take turns with the author's slides. A guide of slides alone,
  // each with one window of drawing, is made of them too.
  const windows=Object.values(crops[section]||{});
  el('workshop').classList.toggle('slides',!!pageViews[section] ||
    !course.querySelector('[data-plate]') && windows.length>0 && windows.every(page=>page.boxes.length===1 && !page.tag));
  // An upright tablet keeps room for close-ups on every step of a guide that has some.
  el('workshop').classList.toggle('withCloseUps',!!(info?.own?.some(([,detail])=>detail) ||
    pieces[section]?.some((_,i)=>details[section+'-'+(i+1)])));
  // One step with three close-ups or with ten kinds of parts gives the whole guide a wider column beside the drawing,
  // so the drawing keeps its size from step to step.
  el('workshop').classList.toggle('crowded',!!(info?.own?.some(([,detail])=>detail>2) ||
    pieces[section]?.some((_,i)=>details[section+'-'+(i+1)]>2) ||
    [...course.querySelectorAll('[data-tray]')].some(step=>step.dataset.tray.split(' ').length>9)));
  const chapters = [...course.querySelectorAll('.chapter')];
  const steps = [...course.querySelectorAll('.step')];
  // A single path covers every illustrated step, including separate modules.
  // A stage with no substeps (such as the Flipper handset) is one step.
  const route=steps.flatMap((step,index)=>{
    const numbers=sequences[section]?.[index];
    return (numbers?.length?numbers:[null]).map(frame=>({step,index,frame}));
  });
  // Change the batteries comes after the last building step and has its own count.
  const service=route.filter(r=>r.step.closest('[data-service]')).length, built=route.length-service;
  const start=node('button','');
  const zero=node('span','0'), startTitle=node('span',' · '+t('about'));
  zero.className='chapterIndex';
  start.append(zero,startTitle);
  start.setAttribute('aria-label','0 · '+t('about'));
  start.onclick=()=>{ introduce(); el('title').focus({preventScroll:true}); };
  const buttons = chapters.map((chapter,i)=>{
    for (const span of chapter.querySelectorAll('h2 span[lang]')) span.hidden=span.lang!==root.lang;
    const title=chapter.dataset.tab?t(chapter.dataset.tab):chapter.querySelector('h2 span:not([hidden])').textContent;
    // A heading that only repeats its button leaves the room to the step.
    chapter.querySelector('h2').classList.toggle('repeated',!chapter.dataset.tab);
    const button=node('button','');
    const number=node('span',String(i+1));
    number.className='chapterIndex';
    button.append(number,node('span',' · '+title));
    button.setAttribute('aria-label',(i+1)+' · '+title);
    button.onclick=()=>choose(route.findIndex(r=>r.step===chapter.querySelector('.step')),true);
    return button;
  });
  el('chapters').replaceChildren(start,...buttons);
  el('chapters').setAttribute('aria-label',el('title').textContent);
  const select=el('stepNumber');
  select.parentElement.hidden=route.length<2;
  // Module drawings carry their number in the complete build. Keep local progress too.
  const numbers=route.map((r,i)=>info?.own ? Number(r.step.dataset.step) : i+1);
  options('stepNumber',route.map((r,i)=>[String(i),t(onlyNotes() ? 'note' : 'step')+' '+numbers[i]+
    (i>=built ? ' · '+(i+1-built)+'/'+service : (numbers[i]===i+1 ? ' / ' : ' · '+(i+1)+'/')+built)]));
  numbers.forEach((n,i)=>select.options[i].dataset.number=n);
  select.dataset.built=built;
  select.onchange=()=>choose(select.selectedIndex);
  el('stepPrev').onclick=()=>select.selectedIndex ? choose(select.selectedIndex-1,false,true) : start.onclick();
  el('stepNext').onclick=()=>choose(select.selectedIndex+1,false,true);
  // A screen reader hears the same words as the list shows: notes where we have only short notes.
  select.setAttribute('aria-label',t(onlyNotes() ? 'note' : 'step'));
  el('stepPrev').setAttribute('aria-label',t(onlyNotes() ? 'prevNote' : 'prevStep'));
  el('stepNext').setAttribute('aria-label',t(onlyNotes() ? 'nextNote' : 'nextStep'));
  el('printStep').textContent=t(onlyNotes() ? 'printNote' : 'printStep');
  // The overview holds what is true of the whole robot. No step repeats it.
  function introduce() {
    introducing=true;
    closePages();
    el('about').hidden=false;
    el('workshop').hidden=true;
    askForReport();
    el('guideWiring').open=false;
    for (const button of buttons) button.removeAttribute('aria-current');
    start.setAttribute('aria-current','step');
    revealChapter();
    const at=progress.get(section) || 0, first=el('startBuild');
    first.textContent=at ? t(onlyNotes() ? 'continueNotes' : 'continueBuild')+' · '+select.options[at].text
      : t(onlyNotes() ? 'showNotes' : 'startBuild');
    first.onclick=()=>choose(at,true);
    // With only short notes of ours, the original guide is the first and main button.
    const original=el('originalGuide'), source=onlyNotes() && guides.get(sourceId());
    original.hidden=!source;
    original.textContent=t('openOriginal');
    if (source) original.href=source;
    else original.removeAttribute('href');
    scrollTo(0,0);
  }
  function choose(position,focus=false,move=false) {
    if (!route[position]) return;
    const reading=move && scrollY>0;
    introducing=false;
    closePages();
    el('about').hidden=true;
    el('workshop').hidden=false;
    start.removeAttribute('aria-current');
    const {step}=route[position];
    for (const span of step.querySelectorAll('span[lang]')) span.hidden=span.lang!==root.lang;
    numberLines(step);
    progress.set(section,position);
    el('guideWiring').open=position===route.length-1;
    select.parentElement.style.setProperty('--done',Math.min(1,(position+1)/built));
    const active=step.closest('.chapter');
    chapters.forEach((chapter,i)=>{
      chapter.hidden=chapter!==active;
      if (!chapter.hidden) buttons[i].setAttribute('aria-current','step');
      else buttons[i].removeAttribute('aria-current');
    });
    revealChapter();
    for (const s of steps) {
      const hide=s!==step;
      if (s.parentElement.hidden!==hide) s.parentElement.hidden=hide;
    }
    select.selectedIndex=position;
    askForReport();
    el('stepNext').disabled=position===route.length-1;
    const page=Number(step.dataset.page);
    sourceLink(page,step.dataset.extraPages);
    clearPreview();
    el('frameHint').hidden=true;
    el('summaryView').hidden=true;
    el('summaryView').onclick=null;
    const openPage=()=>{
      el('workshop').hidden=true;
      el('reader').hidden=false;
      magnify(false);
      turn(page);
      el('reader').scrollIntoView();
      el('toSteps').focus({preventScroll:true});
    };
    drawStep(position,step,openPage,{drawings:el('drawings'),frameHint:el('frameHint'),
      summaryView:el('summaryView'),seePage:el('seePage')});
    el('toSteps').onclick=()=>{
      let start=steps.findIndex(s=>Number(s.dataset.page)===current);
      if (start<0) {
        const prior=Math.max(0,...steps.map(s=>Number(s.dataset.page)).filter(n=>n<=current));
        start=prior?steps.findIndex(s=>Number(s.dataset.page)===prior):steps.findIndex(s=>Number(s.dataset.page)>0);
      }
      choose(page===current ? position : route.findIndex(r=>r.index===Math.max(start,0)),true);
    };
    // One drawing leads. Next come the close-ups and the parts, together in one box, then the words and the source pages.
    const views=[...el('drawings').children];
    const lead=views.find(v=>['build','reference'].includes(v.dataset.kind)) || views[0];
    lead?.classList.add('lead');
    const near=['detail','parts'].flatMap(kind=>views.filter(v=>v!==lead && v.dataset.kind===kind));
    if (near.length) {
      const row=node('div',''), strip=near[0].querySelector('.insets');
      row.classList.toggle('pair',near.length>1);
      // Three close-ups or more need the whole width of a narrow box.
      row.classList.toggle('many',strip?.childElementCount>2);
      row.append(...near);
      const box=node('div','');
      box.className='closeUps';
      box.append(row);
      lead.after(box);
      fitCloseUps(strip);
    }
    if (focus) {
      const heading=active.querySelector('h2');
      heading.tabIndex=-1;
      heading.focus({preventScroll:true});
    }
    // A photo has no height before it arrives. Until then the step is as tall as the screen, so the page can stay in place.
    const picture=lead?.querySelector('img'), coming=(focus || reading) && picture && !picture.complete;
    el('workshop').style.minHeight=coming ? '100dvh' : '';
    if (coming) picture.addEventListener('load',()=>{ if (picture.isConnected) el('workshop').style.minHeight=''; },{once:true});
    if (focus || reading) el('place').scrollIntoView();
  }
  // Draw into detached elements for printing. Never page through the live
  // reader, change its zoom or overwrite a builder's place to prepare a book.
  function drawStep(position,step,openPage,target) {
    const {index,frame}=route[position], page=Number(step.dataset.page);
    const {drawings,frameHint,seePage}=target;
    const plate=step.dataset.plate;
    // A battery step usually has no page in the original.
    seePage.hidden=!!plate || position>=built && !page;
    if (supplements[section]?.own) {
      seePage.hidden=true;
      // The last drawing in each Core Set sequence is a check of the finished assembly.
      frameHint.hidden=info.boxed && position===built-1 || step.dataset.hint==='';
      frameHint.textContent=t(step.dataset.hint || 'added');
      drawings.append(...ownAssembly(index+1,Number(step.dataset.step)));
    } else if(plate) {
      if (openPage && page>0 && page<=pagesFor(section)?.length) {
        // Our drawing explains the author's page. It never takes its place.
        seePage.hidden=false;
        const [thumb]=companionPage(page,openPage,seePage);
        thumb.classList.add('drawing');
        thumb.prepend(node('b',t('original')+' · '+page));
        drawings.append(thumb);
      }
      if (step.dataset.tray) drawings.append(drawing(partTray(step.dataset.tray,'own/parts','.webp'),'parts',index+1));
      const view=art('illustrations/assemblies/'+plate+'.png',step.querySelector(':scope>span[lang]:not([hidden])').textContent);
      view.className='plate';
      // The hint says from which side the robot is seen and what the full colours mean. Empty: a cable is led on a loose part.
      // Where the steps list their parts, one without a list adds none. Neither does a step that changes the batteries.
      const bare=position>=built || !step.dataset.tray && course.querySelector('[data-tray]');
      const hint=(step.dataset.hint ?? 'added').split(' ').filter(key=>key!=='added' || !bare).join(' ');
      frameHint.hidden=!hint;
      if (hint) frameHint.textContent=hint.split(' ').map(t).join(' ');
      if (hint.split(' ').includes('benchGuide')) {
        const link=node('a',t('benchGuide'));
        link.href=el('modelDirectory').href.replace('/tree/','/blob/')+'/START.md';
        link.target='_blank';
        link.rel='noopener';
        frameHint.textContent=hint.split(' ').filter(key=>key!=='benchGuide').map(t).join(' ');
        frameHint.append(link);
      }
      drawings.append(drawing(view,'build',index+1));
    } else if (pieces[section]) {
      // Changing the batteries is ours, so it has no page in the author's manual.
      seePage.hidden=!page;
      seePage.textContent=t('fullPage')+' '+page;
      seePage.onclick=openPage;
      // Steps that build a module on the table say so above the drawing.
      const hint=step.dataset.hint;
      frameHint.hidden=!hint;
      if (hint) frameHint.textContent=hint.split(' ').map(t).join(' ');
      drawings.append(...assembly(step));
    } else if (models[section]) {
      const suffix=models[section][3]?.[index]||'';
      const view=art('illustrations/cad/'+section+suffix+'.png',el('title').textContent);
      view.className='plate';
      if(frame) showFrame(index,frame,step,view,position===route.length-1,target);
      else drawings.append(drawing(view,models[section][3]?'build':'reference',index+1));
      seePage.textContent=t('original');
      seePage.onclick=openPage;
    } else if(pageViews[section]?.[page]){
      drawings.append(pageDrawing(page));
      if (openPage) {
        const [thumb]=companionPage(page,openPage,seePage);
        thumb.classList.add('drawing');
        thumb.prepend(node('b',t('original')+' · '+page));
        drawings.append(thumb);
      }
    } else {
      // A counted tray can accompany an unaltered page of the original manual.
      const [thumb]=companionPage(page,openPage,seePage);
      // In a guide that also has drawings of ours, the page has a line above it as they do, so it stands in the same place.
      const mixed=Object.keys(pageViews[section]||{}).length>0;
      if (thumb && (course.querySelector('[data-plate]') || mixed)) {
        thumb.classList.add('drawing');
        thumb.classList.toggle('paged',mixed);
        thumb.prepend(node('b',t('original')+' · '+page));
      }
      drawings.append(...thumb ? [thumb] : []);
      if (step.dataset.tray) drawings.append(drawing(partTray(step.dataset.tray,'own/parts','.webp'),'parts',index+1));
    }
  }
  const print=el('printGuide');
  print.hidden=args.has('native') || (self.origin==='null' && parent!==self);
  print.querySelector('span').textContent=t(onlyNotes() ? 'printNotes' : 'printGuide');
  print.onclick=()=>openPrintOptions(position=>{
    if (position<0) return printLeaf({about:true});
    const original=route[position].step, caption=original.cloneNode(true);
    for (const span of caption.querySelectorAll('span[lang]')) span.hidden=span.lang!==root.lang;
    numberLines(caption);
    const target={drawings:node('div',''),frameHint:node('p',''),summaryView:node('button',''),seePage:node('button','')};
    target.frameHint.hidden=true;
    drawStep(position,caption,null,target);
    return printLeaf({...target,position,step:{chapter:original.closest('.chapter'),caption}});
  });
  about(built);
  if (introducing) introduce();
  else choose(progress.get(section)||0);
}
// Two or more close-ups stand in as many columns as make them largest in the room beside the parts.
let closeUpRoom;
function fitCloseUps(strip) {
  closeUpRoom?.disconnect();
  if (!strip) return;
  const pictures=[...strip.querySelectorAll('img')];
  const fit=()=>{
    const {clientWidth:w,clientHeight:h}=strip, widest=Math.max(...pictures.map(p=>p.naturalWidth/p.naturalHeight || 1));
    const size=across=>Math.min(w/across/widest,h/Math.ceil(pictures.length/across));
    const across=pictures.map((_,i)=>i+1).reduce((best,n)=>size(n)>size(best) ? n : best);
    strip.style.setProperty('--across',across);
  };
  for (const picture of pictures) picture.addEventListener('load',fit,{once:true});
  closeUpRoom=new ResizeObserver(fit);
  closeUpRoom.observe(strip);
}
// The question stands at the last building step, where the robot is finished. Elsewhere it waits below the guide.
function askForReport() {
  const box=el('feedback'), steps=el('stepNumber');
  const done=!el('workshop').hidden && !el('instructions').hidden && steps.selectedIndex===steps.dataset.built-1;
  box.classList.toggle('done',done);
  // Moving an element takes the focus from it, so a box that is in its place stays, and a moved one gets it back.
  const next=el(done ? 'references' : 'attribution');
  if (box.nextElementSibling===next) return;
  const focused=box.contains(document.activeElement) && document.activeElement;
  next.before(box);
  if (focused) focused.focus({preventScroll:true});
}
function about(steps) {
  const whole=section===guide, own=supplements[section];
  const shown=whole || own?.own || own?.cover ? section : guide;
  const old=el('portrait').querySelector('img');
  if (old?.src.startsWith('blob:')) URL.revokeObjectURL(old.src);
  el('portrait').replaceChildren(...(hasPictures(shown) ? [cataloguePicture(shown,whole && version)] : []));
  const count=t(onlyNotes() ? 'notes' : 'steps').replace('#',steps);
  const facts=[whole && levels[guide] && t('level-'+levels[guide].level), count, kitLabel(version)].filter(Boolean);
  const unchecked=colourOf(version)==='red';
  el('facts').replaceChildren(node('span',facts.join(' · ')),...unchecked ? [] : [versionMark(version,true)]);
  el('unchecked').hidden=!unchecked;
  // A trial is complete and checked. Its own sentence says what is still open. Some guides have a sentence of their own.
  el('unchecked').textContent=['trial',version].includes(status[version]) ? reasons[status[version]].text[locale] : t('unchecked');
  el('shortNotes').hidden=!onlyNotes();
  el('shortNotes').textContent=onlyNotes() ? reasons[status[version]].text[locale] : '';
  const rows=whole && (overviews[version] || overviews[guide]) || [];
  el('abilities').hidden=!rows.length;
  el('abilitiesTitle').textContent=t('abilities');
  el('features').replaceChildren(...rows.map(row=>node('li',row[locale])));
  el('needs').hidden=!el('partsList').childElementCount || (guide==='driving-base' && !whole);
}
// Frame a part of a page in CSS without altering the original page or its credits.
function cutout(picture,w,h,[x,y,width,height]) {
  const window=node('span','');
  window.className='cutout';
  window.style.aspectRatio=width+'/'+height;
  window.style.setProperty('--ratio',width/height);
  window.style.setProperty('--natural',width+'px');
  picture.style.width=100*w/width+'%';
  picture.style.height=100*h/height+'%';
  picture.style.left=-100*x/width+'%';
  picture.style.top=-100*y/height+'%';
  window.append(picture);
  return window;
}
function cataloguePicture(id,variant) {
  const wrapper=node('span','');
  wrapper.className='portrait';
  const picture=node('img','');
  picture.alt='';
  picture.loading='lazy';
  picture.decoding='async';
  if (supplements[id]?.own) {
    picture.src='illustrations/own/'+id+'/cover.webp';
    wrapper.append(picture);
  } else if (supplements[id]?.cover) {
    picture.src='illustrations/assemblies/'+supplements[id].cover+'.png';
    wrapper.append(picture);
  } else if (covers[id]) {
    const [page,w,h,...box]=covers[id];
    picture.src=sourceFor(id,page-1);
    wrapper.append(cutout(picture,w,h,box));
  } else {
    picture.src=sheets.has(id)||bundled.has(id)?'illustrations/covers/'+id+'.png':sourceFor(id,0);
    wrapper.append(picture);
  }
  // Versions that share a guide can each have a picture of the finished robot.
  if (portraits.includes(variant)) picture.src='illustrations/covers/'+variant+'.png';
  return wrapper;
}
let kind='';
// As many as fit one row of a wide window. The style sheet hides what a narrower one has no room for.
const PREVIEW=6;
const filters=['kit','level','colour'].map(el);
// Keep the precise part on each card and group it with the matching set's extras.
const setFilter=kit=>kit.replace(/-colour$/, '-plus');
const kitLabel=id=>sets[id]?.map(kit=>t('short-'+kit)).join(' / ');
// Without a checked parts list, the set number of the original guide has to do, on the card and in the filter.
const setOf=p=>kitLabel(p.id) || (/^\d+$/.test(p.kit) ? 'LEGO '+p.kit : '');
const setsOf=p=>sets[p.id]?.map(setFilter) || {31313:['home'],45544:['core']}[p.kit] || [];
// One card: the robot, how hard it is and which set it takes. The mark says how sure we are of the guide.
function card(item,fitting) {
  const shown=fitting.guide || item.id, ready=hasPictures(shown);
  const button=node('button','');
  button.dataset.id=item.id;
  const title=node('span','');
  title.className='modelName';
  title.append(node('b',profileName(item.profiles[0])),versionMark(fitting.id));
  if (ready) button.append(cataloguePicture(shown));
  button.append(title);
  const set=setOf(fitting);
  button.append(node('small',[levels[shown] && t('level-'+levels[shown].level),set].filter(Boolean).join(' · ')));
  button.onclick=()=>{
    selected=item;
    version=fitting.id;
    options('module',[[item.id,t(item.id==='quadcopter'?'quadAirframe':'base')],...Object.keys(item.modules||{}).map(k=>[item.id+'/'+k,moduleName(item,k)])]);
    view(true);
    selectTab(el('buildTab'));
    introducing=true;
    show();
    el('title').focus();
    scrollTo(0,0);
  };
  return button;
}
let cataloguePending=false;
function drawCards() {
  cataloguePending=false;
  const term=el('find').value.toLowerCase().trim().split(/\s+/), searching=!!term[0];
  const [set,level,colour]=filters.map(select=>select.value);
  const found=Object.fromEntries(Object.keys(kinds).map(id=>[id,{cards:[]}]));
  for (const item of items) {
    let profiles=item.profiles;
    // Match a version name or kit number
    // (e.g. 95650) on the same profile as the set and colour filters.
    if (searching && ['discovery','enterprise','track3r'].includes(item.id)) {
      const matches=profiles.map(p=>[p.name,profileName(p),p.id,p.kit,...variants[p.id].name].join(' ').toLowerCase().split(/\s+/));
      const specific=term.filter(w=>matches.some(words=>words.includes(w)));
      profiles=profiles.filter((p,i)=>specific.every(w=>matches[i].includes(w)));
    }
    const fitting=profiles.filter(p=>(!set || setsOf(p).includes(set)) &&
      (!level || levels[p.guide || item.id]?.level===level) && (!colour || colourOf(p.id)===colour))
      .sort((a,b)=>rank(b.id)-rank(a.id))[0];
    if (!fitting) continue;
    const words=[item.group,item.author,introductions[item.id].summary[locale],introductions[item.id].summary[0],kinds[kindOf[item.id]].name[locale],search[item.id],...item.profiles.flatMap(p=>
      [p.name,profileName(p),...(variants[p.id]?.name || []),p.id,p.lesson,p.kit,...Object.values(p.ports).map(t)])].join(' ').toLowerCase();
    if (!term.every(w=>words.includes(w))) continue;
    found[kindOf[item.id]].cards.push([item,fitting]);
  }
  for (const {cards} of Object.values(found)) {
    const work=([item,p])=>levels[p.guide || item.id]?.work || 0;
    cards.sort((a,b)=>rank(b[1].id)-rank(a[1].id) || work(a)-work(b));
  }
  const all=Object.values(found).flatMap(({cards})=>cards), narrowed=searching || filters.some(select=>select.value);
  el('cards').querySelectorAll('img').forEach(img=>URL.revokeObjectURL(img.src));
  // The kinds are the way in. Each button says how many robots are left with these filters.
  el('kinds').replaceChildren(...['',...Object.keys(kinds)].map(id=>{
    const button=node('button',''), count=id ? found[id].cards.length : all.length;
    button.dataset.kind=id;
    button.setAttribute('aria-pressed',String(id===kind));
    if (id) {
      const picture=node('img','');
      picture.alt='';
      picture.src=cataloguePicture(kinds[id].cover).querySelector('img').src;
      button.append(picture);
    }
    button.append(node('span',id ? kinds[id].name[locale] : t('allKinds')),node('small',String(count)));
    button.classList.toggle('empty',!count);
    button.onclick=()=>{
      kind=id;
      drawCards();
      el('kinds').querySelector('[data-kind="'+id+'"]').focus({preventScroll:true});
    };
    return button;
  }));
  const rows=[];
  const heading=(text,count)=>{
    const h=node('h2',text+' ');
    h.append(node('small',String(count)));
    return h;
  };
  for (const [id,{cards}] of Object.entries(found)) {
    if (!cards.length || kind && kind!==id) continue;
    // Without a kind or a filter, every kind shows its first row.
    const short=!kind && !narrowed && cards.length>PREVIEW;
    const h=heading(kinds[id].name[locale],cards.length);
    if (!kind) rows.push(h);
    if (short) {
      const more=node('button',t('showAll'));
      more.className='showAll';
      more.setAttribute('aria-label',t('showAll')+' · '+kinds[id].name[locale]);
      more.onclick=()=>{
        kind=id;
        drawCards();
        scrollTo(0,0);
      };
      h.append(more);
    }
    const grid=node('div','');
    grid.className='grid'+(short ? ' short' : '');
    grid.append(...cards.map(([item,fitting])=>card(item,fitting)));
    rows.push(grid);
  }
  if (!rows.length) rows.push(node('p',t('none')));
  el('cards').replaceChildren(...rows);
  el('clear').hidden=!narrowed;
}
const tabs=['buildTab','ideasTab','variantsTab'].map(el);
function selectTab(active) {
  for (const tab of tabs) {
    tab.setAttribute('aria-selected',String(tab===active));
    tab.tabIndex=tab===active ? 0 : -1;
    el(tab.getAttribute('aria-controls')).hidden=tab!==active;
  }
  el('chapters').hidden=active!==el('buildTab');
  askForReport();
  if (active===el('buildTab')) revealChapter();
}
for (const tab of tabs) {
  tab.onclick=()=>selectTab(tab);
  tab.onkeydown=event=>{
    const shown=tabs.filter(tab=>!tab.hidden), at=shown.indexOf(tab), last=shown.length-1;
    const next={ArrowLeft:at ? at-1 : last,ArrowRight:at<last ? at+1 : 0,Home:0,End:last}[event.key];
    if (next===undefined) return;
    event.preventDefault();
    event.stopPropagation();
    selectTab(shown[next]);
    shown[next].focus();
  };
}
// Versions of one robot, for other sensors, tools or sets.
function showVersions() {
  const {profiles}=selected;
  el('variantsTab').hidden=profiles.length===1;
  el('variantsHint').textContent=t('variantsHint');
  el('versions').replaceChildren(...profiles.length===1 ? [] : profiles.map(p=>{
    const {name,about}=variants[p.id], button=node('button','');
    button.dataset.version=p.id;
    button.setAttribute('aria-pressed',String(p.id===version));
    if (profiles.some(p=>p.guide || portraits.includes(p.id))) button.append(cataloguePicture(p.guide || selected.id,p.id));
    button.append(node('b',name[locale]),versionMark(p.id,true),node('span',about?.[locale] || ''),
      node('small',[p.id===version && '✓ '+t('variantNow'),kitLabel(p.id) || (p.kit!=='EV3' && p.kit)].filter(Boolean).join(' · ')));
    button.onclick=()=>{
      version=p.id;
      introducing=true;
      show();
      selectTab(el('buildTab'));
      el('buildTab').focus();
    };
    return button;
  }));
}
function showPart(number) {
  const {picture,name,kits}=partCards[number];
  const aliases=Object.keys(partAliases).filter(key=>partAliases[key]===number);
  el('partNumber').textContent=[number,...aliases].join(' / ');
  el('partName').textContent=name[locale];
  el('partPicture').src='data:image/webp;base64,'+picture;
  el('partLength').hidden=!lengths[number];
  el('partLength').textContent=lengths[number] || '';
  el('partLength').title=t('length');
  el('partSets').hidden=!kits.length;
  el('partSets').replaceChildren(node('strong',t('partIn')),...kits.map(kit=>node('span',t('kit-'+kit))));
  el('closePart').setAttribute('aria-label',t('close'));
  el('partCard').showModal();
}
el('closePart').onclick=()=>el('partCard').close();
el('partCard').onclick=event=>{
  if (event.target===el('partCard')) el('partCard').close();
};
function partLine(tag,text) {
  const line=node(tag,'');
  for (const token of text.split(/(\(?\b\d{4,5}\b\)?)/)) {
    const word=token.replace(/[()]/g,'');
    const number=partAliases[word] || word;
    if (!Object.hasOwn(partCards,number)) {
      line.append(token);
      continue;
    }
    const button=node('button',word);
    button.type='button';
    button.dataset.part=word;
    button.setAttribute('aria-haspopup','dialog');
    button.setAttribute('aria-label',word+' · '+partCards[number].name[locale]);
    button.onclick=()=>showPart(number);
    const group=node('span','');
    group.className='partRef';
    group.append(token.startsWith('(')?'(':'',button,token.endsWith(')')?')':'');
    line.append(group);
  }
  return line;
}
// Keep quantities and alternatives together, even when translations wrap differently.
function showParts() {
  if (el('partCard').open) el('partCard').close();
  const list=el('partsList');
  list.replaceChildren();
  // A module's note goes before the version's, and both before the guide's own.
  const groups=Object.entries((section!==guide && needs[section]) || needs[version] || needs[guide] || needs[selected.id] || {});
  el('needsTitle').textContent=groups.length ? t('need-'+groups[0][0]) : '';
  for (const [group,rows] of groups) {
    const fold=group==='details';
    const box=fold ? node('details','') : list;
    if (fold) list.append(box);
    if (list.childElementCount) box.append(node(fold?'summary':'h3',t('need-'+group)));
    if (rows.length===1) {
      box.append(partLine('p',rows[0][locale]));
    } else {
      const items=node(group==='choose'?'ol':'ul','');
      for (const row of rows) items.append(partLine('li',row[locale]));
      box.append(items);
    }
  }
}
function introduction(id) {
  const {summary}=introductions[id], {projects,use=[]}=introductions[guide] || introductions[id];
  // A version with features of its own, or with its own drawings, says what it is in its own words.
  el('summary').textContent=((guide!==id || version!==id && overviews[version]) && variants[version]?.about || summary)[locale];
  // Limits and motor directions of our own models belong beside the tasks, where the program is written.
  el('use').hidden=!use.length;
  el('useTitle').textContent=t('projectSetup');
  el('use').replaceChildren(el('useTitle'),...use.map(text=>node('p',text[locale])));
  showParts();
  el('ideas').replaceChildren(...projects.map(key=>{
    const li=node('li','');
    const brief=node('dl','');
    for (const [field,label] of [['setup','projectSetup'],['task','projectTask'],['check','projectCheck']]) {
      // Show only the safe planning instructions for the unloaded arm of our own guide.
      const paper=id==='robot-arm' && supplements[id]?.redrawn && (key==='grasp' || key==='transfer');
      const body=paper ? t(field==='setup'?'armPaper':'armPaper-'+key+'-'+field)
                       : activities[key][field][locale];
      brief.append(node('dt',t(label)),node('dd',body));
    }
    const outside=(text,url,id)=>{
      const link=node('a',text+' ↗');
      link.href=url;
      if (args.has('native')) link.onclick=event=>{
        event.preventDefault();
        parent.postMessage({guide:'source',id},'*');
      };
      link.target='_blank';
      link.rel='noopener noreferrer';
      return link;
    };
    li.append(node('h3',activities[key].name[locale]));
    if (pages[key]) {
      const course=node('p',t('coursePage')), alone=node('details','');
      course.className='coursePage';
      course.append(node('br',''));
      for (const [name,url] of Object.entries(pages[key])) course.append(outside(name,url,'project/'+key+'/'+name),' ');
      alone.append(node('summary',t('withoutCourse')),brief);
      li.append(course,alone);
    } else li.append(brief);
    if (sources[key]) li.append(outside(t('inspired')+' '+sources[key][0],sources[key][1],'project/'+key));
    return li;
  }));
}
// Every guide asks for the one thing we cannot do here: somebody building it. A proven one can still have a fault.
function sure() {
  const reason=reasons[status[version]];
  el('sure').hidden=!reason;
  if (!reason) return;
  el('statusLabel').textContent=markOf(version);
  el('mark').dataset.colour=reason.colour;
  el('why').textContent=reason.text[locale];
  el('finished').textContent=t('finished');
  el('builtIt').textContent=t('builtIt');
  el('problem').textContent=t('problem');
}
// The address of the service that opens an issue without a GitHub account. Empty: only the GitHub button.
const REPORTS='';
// The apps show the guide in a closed frame that lets nothing out unless its content policy names the address.
// An app that does not name it, as every app from before the service, shows only the GitHub button.
const inApp=self.origin==='null' || args.has('native');
const policy=document.querySelector('meta[http-equiv="Content-Security-Policy"]')?.content || '';
const direct=!!REPORTS && (!inApp || !!policy.match(/connect-src [^;]*/)?.[0].split(' ').includes(new URL(REPORTS).origin));
const ticks={builtIt:['builtHolds','builtSame','builtMoves','builtRuns'],
  problem:['issueFit','issuePicture','issueParts','issueText','issueLoose']};
// A display model is never powered, as its own steps say, so its report asks only about building.
const powered=['builtMoves','builtRuns'];
const displayOnly=()=>!!courses.get(guide)?.querySelector('[data-hint~="quadStatic"]');
// What the reader wrote stays here until it has arrived, also when the form is closed meanwhile. Every kind of
// report on every guide has its own place, so an answer never reaches another report.
const unsent=new Map();
let openKey;
const newId=()=>Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join('');
function openReport(kind) {
  const key=openKey=[kind,version,section].join(' '), kept=unsent.get(key) || {};
  const name=el('title').textContent;
  el('reportTitle').textContent=t(kind)+' · '+name;
  el('reportHelp').textContent=t(direct ? 'reportAccount' : 'reportHelp');
  el('reportDirect').hidden=!direct;
  el('reportDirect').querySelector('label').textContent=t('reportNote');
  el('reportNote').value=kept.note || '';
  el('reportPublic').textContent=t('reportPublic');
  el('reportSend').textContent=t('reportSend');
  el('reportState').textContent=kept.word ? t(kept.word) : '';
  el('reportForm').disabled=kept.word==='reportSending';
  el('reportOpen').textContent=t('reportOpen');
  el('closeReport').setAttribute('aria-label',t('close'));
  const step=el('reportStep').querySelector('select'), steps=el('stepNumber');
  el('reportStep').hidden=kind!=='problem' || !steps.options.length;
  // A report from the overview is about the overview, unless a step is chosen.
  const overview=!el('about').hidden;
  const word=t(onlyNotes() ? 'note' : 'step');
  el('reportStep').querySelector('span').textContent=word;
  step.replaceChildren(new Option(t('about'),'',false,overview),...Array.from(steps.options,({dataset:{number}},i)=>
    new Option(number,number,false,!overview && i===steps.selectedIndex)));
  if (kept.step!=null) step.value=kept.step;
  el('reportTicks').replaceChildren(...ticks[kind].filter(key=>!displayOnly() || !powered.includes(key)).map(key=>{
    const label=node('label',''), box=node('input','');
    box.type='checkbox';
    box.value=key;
    box.checked=!!kept.ticks?.includes(key);
    label.append(box,' '+t(key));
    return label;
  }));
  // The title stays in English, so all reports sort together. The robot's link stands before the reader's words,
  // because the first link gives the issue its label.
  let id=kept.id || newId();
  const fill=()=>{
    const note=el('reportNote').value.trim();
    const rows=[...el('reportTicks').querySelectorAll('input')].map(box=>'- ['+(box.checked?'x':' ')+'] '+t(box.value));
    const at=el('reportStep').hidden ? '' : step.value ? (onlyNotes() ? ' · note ' : ' · step ')+step.value : ' · overview';
    const body=['**'+name+'**'+(at&&' · '+(step.value ? word+' '+step.value : t('about'))),'',...rows,'',t('reportPhoto'),'',el('modelDirectory').href,'',...note ? [note,''] : [],
      '`'+(version===section ? section : version+' · '+section)+' · '+editions[guide]+' · '+colourOf(version)+'`'].join('\n');
    const url=new URL('https://github.com/aacchhee/ev3-models/issues/new');
    url.searchParams.set('title',(kind==='problem'?'Problem: ':'Built: ')+name+at);
    url.searchParams.set('body',body);
    el('reportOpen').href=url.href;
    el('reportSend').disabled=!note && !el('reportTicks').querySelector(':checked');
  };
  el('reportSend').onclick=()=>sendReport(kind,key,id);
  el('report').oninput=()=>{
    // Other words make another report. The same words sent again keep their number, so they never become two issues.
    id=newId();
    // The step belongs to the words and ticks, so all three stay together when the form is closed.
    const draft=written();
    if (direct && (draft.note || draft.ticks.length)) unsent.set(key,draft);
    else unsent.delete(key);
    fill();
  };
  fill();
  el('report').showModal();
}
// What the form says now. The step is empty for the overview.
const written=()=>({note:el('reportNote').value,ticks:[...el('reportTicks').querySelectorAll(':checked')].map(box=>box.value),
  step:el('reportStep').hidden ? '' : el('reportStep').querySelector('select').value});
async function sendReport(kind,key,id) {
  const form=el('reportForm'), state=el('reportState'), draft=written();
  const report={id,kind:kind==='builtIt' ? 'built' : 'problem',folder:el('modelDirectory').href.split('/').at(-1),robot:version,guide:section,
    unit:onlyNotes() ? 'note' : 'step',step:Number(draft.step) || null,ticks:draft.ticks,note:draft.note.trim(),
    edition:editions[guide],label:colourOf(version),from:inApp ? 'app' : 'website'};
  // The form may show another report by the time there is something to say about this one.
  const say=(word,...link)=>{
    if (openKey!==key) return;
    state.replaceChildren(t(word)+(link.length ? ' ' : ''),...link);
    form.disabled=word==='reportSending' || word==='reportSent';
  };
  const keep=word=>{
    unsent.set(key,{...draft,id,word});
    say(word);
  };
  keep('reportSending');
  let answer, url;
  try {
    answer=await fetch(REPORTS,{method:'POST',referrerPolicy:'no-referrer',credentials:'omit',signal:AbortSignal.timeout(20000),body:JSON.stringify(report)});
    ({url}=await answer.json());
  } catch {}
  // A page of a hotel or school network can answer instead of the service.
  if (!answer?.ok || !String(url).startsWith('https://github.com/')) {
    keep(answer?.status===429 ? 'reportBusy' : answer && !answer.ok ? 'reportTrouble' : 'reportFailed');
    // Switching the form off took the focus from Send.
    if (openKey===key && el('report').open && [document.body,el('report'),el('reportSend')].includes(document.activeElement)) el('reportSend').focus();
    return;
  }
  unsent.delete(key);
  const link=node('a',t('reportSee'));
  link.href=url;
  link.target='_blank';
  link.rel='noopener noreferrer';
  say('reportSent',link);
}
for (const kind of Object.keys(ticks)) el(kind).onclick=()=>openReport(kind);
el('closeReport').onclick=()=>el('report').close();
el('reportOpen').onclick=()=>el('report').close();
function show() {
  const p = selected.profiles.find(p=>p.id===version);
  // Most versions share the robot's guide. A few have drawings of their own.
  guide = p.guide || selected.id;
  el('modelDirectory').href = 'https://github.com/aacchhee/ev3-models/tree/main/robots/' + encodeURIComponent(selected.id==='track3r' ? selected.id : guide);
  el('modelDirectory').querySelector('span').textContent=t('modelDirectory');
  section = p.guide || el('module').value;
  el('module').hidden = !selected.modules || !!p.guide;
  showVersions();
  el('title').textContent = p.guide ? profileName(selected.profiles[0])+' · '+variants[p.id].name[locale] : profileName(p);
  introduction(selected.id);
  el('sure').open=false;
  sure();
  el('wiring').textContent=t('wiring')+(guide==='quadcopter'?' · '+t('quadVirtual'):'');
  // A guide in parts can list what each part plugs in. The rest show every port of the version.
  const part=section.split('/')[1] || 'base', used=selected.partPorts?.[part];
  const ports=[...'ABCD1234'].filter(port=>p.ports[port] && (used===undefined || used.includes(port)));
  // A module with its own preparation note has its own devices, not the ports of the main build.
  el('guideWiring').hidden=!ports.length || (section!==guide && !!needs[section]);
  el('guideWiring').open=false;
  el('ports').replaceChildren();
  for (const port of ports) {
    const box = document.createElement('div'), pin = node('b',port);
    if (/\d/.test(port)) pin.className = 'sensor';
    const side=p.drive?.indexOf(port) ?? -1;
    const pair=['discovery-dual','enterprise-dual','droidbot-2'].includes(version) && p.ports[port]==='color';
    const role=p.roles?.[port];
    const kind=p.ports[port];
    const roleName=role && labels['role-'+role]?.[locale];
    const modelRole='port-'+version+'-'+port;
    const name=labels[modelRole] ? t(kind)+' · '+t(modelRole) : pair ? t(port==='1' ? 'colourLeft' : 'colourRight') :
      roleName ? (role===kind && role!=='touch' ? roleName : roleName+' · '+t(kind)) :
      t(side<0 ? role || kind : side===0 ? 'wireLeft' : 'wireRight');
    const number=p.optionalParts[port];
    const device=number==='53787'?partCards[number].name[locale]:name;
    // Within one part, only what that part can do without is optional.
    const optional=used===undefined || !!selected.partOptional?.[part]?.includes(port);
    box.append(pin,number ? partLine('span',device+' '+number+(optional ? ' · '+t('optional') : '')) : node('span',name));
    el('ports').append(box);
  }
  showCourse();
  el('reader').hidden = courses.has(section) || !pagesFor(section);
  el('sheet').classList.remove('big');
  magnify(false);
  if (!el('reader').hidden) {
    let saved;
    try { saved = localStorage.getItem('guide-page-'+section); } catch {}
    turn(Number(saved)||1);
  }
}
function turn(n) {
  const pages = pagesFor(section);
  current = Math.min(pages.length,Math.max(1,Math.round(n)||1));
  closeOverview();
  sourceLink(current);
  el('guideWiring').open=current===pages.length;
  const extra=el('pageDetail');
  extra.hidden=!pageViews[section]?.[current];
  extra.replaceChildren();
  if(!extra.hidden) extra.append(pageDrawing(current));
  const alternatives=related[section]?.[current]||[];
  const also=el('compare');
  also.hidden=!alternatives.length;
  also.replaceChildren(node('span',t('compare')),...alternatives.map(p=>{
    const button=node('button',t('page')+' '+p);
    button.onclick=()=>turn(p);
    return button;
  }));
  if (image) URL.revokeObjectURL(image);
  image = sourceFor(section,current-1);
  el('lens').classList.remove('wide');
  el('picture').src = image;
  el('picture').alt = el('title').textContent+' · '+t('page')+' '+current;
  el('sheet').scrollTo(0,0);
  el('page').max = el('jump').max = pages.length;
  el('page').value = el('jump').value = current;
  el('pages').textContent = '/ '+pages.length;
  el('prev').disabled = current===1;
  el('next').disabled = current===pages.length;
  askForReport();
  try {localStorage.setItem('guide-page-'+section,current);} catch {}
}
function translate() {
  const id=Object.keys(languages)[locale];
  document.documentElement.lang = el('lang').value = id;
  el('moreRobots').textContent=t('moreRobots');
  el('moreRobots').href='proprietary.html?lang='+id;
  document.title = 'Brick Studio · '+t('heading');
  zoom(scale);
  el('zoomControls').setAttribute('aria-label',t('zoom'));
  for (const id of ['heading','wiring']) el(id).textContent=t(id);
  el('back').textContent='← '+t('back');
  for (const id of ['list','buildTab','ideasTab','variantsTab']) {
    const button=el(id);
    button.querySelector('span').textContent=t(id);
    button.setAttribute('aria-label',t(id));
    button.title=t(id);
  }
  for (const id of ['prev','next','focus','overview']) {
    el(id).title=t(id);
    el(id).setAttribute('aria-label',t(id));
  }
  el('overview').textContent=t('overview');
  el('toSteps').textContent=t('toSteps');
  el('printPage').textContent=t('printPage');
  el('stepPrev').textContent=t('stepBack');
  el('stepNext').textContent=t('stepForward');
  el('closeDetail').setAttribute('aria-label',t('close'));
  el('jump').setAttribute('aria-label',t('page'));
  el('lens').querySelector('p').textContent=t('lens');
  el('lens').querySelector('div').setAttribute('aria-label',t('magnify'));
  for (const id of ['find','level','kit','less','more','page','module']) el(id).setAttribute('aria-label',t(id));
  el('find').placeholder=t('find');
  el('clear').textContent=t('clear');
  el('kinds').setAttribute('aria-label',t('allKinds'));
  el('lang').setAttribute('aria-label',t('language'));
  updateResourceButton();
  options('level',[['',t('level')],...['easy','medium','hard'].map(level=>[level,t('level-'+level)])],el('level').value);
  options('kit',[['',t('kit')],...['core','core-plus','home','home-plus','two','more'].map(set=>[set,t('set-'+set)])],el('kit').value);
  el('colour').setAttribute('aria-label',t('colours'));
  options('colour',[['',t('checked')],...COLOURS.map(c=>[c,t(c)])],el('colour').value);
  // Do not recreate hidden cards and re-request their pictures while reading.
  if (!selected) drawCards();
  else {
    cataloguePending=true;
    const portsOpen=el('guideWiring').open;
    const reading=!el('reader').hidden && courses.has(section);
    const page=current;
    options('module',[[selected.id,t(selected.id==='quadcopter'?'quadAirframe':'base')],...Object.keys(selected.modules||{}).map(k=>[selected.id+'/'+k,moduleName(selected,k)])],el('module').value);
    show();
    if (reading) {
      el('workshop').hidden=true;
      el('reader').hidden=false;
      turn(page);
    }
    el('guideWiring').open=portsOpen;
  }
}
// The pack is data only. Never insert its strings into HTML or use its keys as URLs.
async function readPack(file) {
  const header = await file.slice(0,12).arrayBuffer();
  if (new TextDecoder().decode(header.slice(0,8))!=='EV3BOOK1') throw Error();
  let offset=12+new DataView(header).getUint32(8,true);
  if (offset>1_000_000 || offset>=file.size) throw Error();
  const index=JSON.parse(await file.slice(12,offset).text());
  const sections=new Map(), keys=new Set();
  for (const [key,sizes] of Object.entries(index)) {
    if (!guides.has(key) || !Array.isArray(sizes) || !sizes.length || sizes.length>2000) throw Error();
    keys.add(key.split('/')[0]);
    sections.set(key,sizes.map(size=>{
      if (!Number.isInteger(size) || size<12 || size>10_000_000) throw Error();
      const start=offset;
      offset+=size;
      return [start,offset];
    }));
  }
  if (!sections.size || offset!==file.size) throw Error();
  return {file,sections,keys};
}
function storedPack() {
  return new Promise((resolve,reject)=>{
    const db=indexedDB.open('ev3-builds',1);
    db.onupgradeneeded=()=>db.result.createObjectStore('book');
    db.onerror=db.onblocked=reject;
    db.onsuccess=()=>{
      const tx=db.result.transaction('book');
      const req=tx.objectStore('book').get('current');
      tx.oncomplete=()=>resolve(req.result);
      tx.onabort=reject;
      db.result.close();
    };
  });
}
let thumbnails=[];
function closePages() {
  closeOverview();
  el('reader').hidden=true;
}
function closeOverview() {
  el('thumbs').replaceChildren();
  el('thumbs').hidden=true;
  el('overview').setAttribute('aria-expanded','false');
  for (const url of thumbnails) URL.revokeObjectURL(url);
  thumbnails=[];
}
function overview(start) {
  closeOverview();
  const box=el('thumbs'), pages=pagesFor(section);
  box.hidden=false;
  el('overview').setAttribute('aria-expanded','true');
  const group=(symbol,to)=>{
    const button=node('button',symbol);
    button.onclick=()=>overview(to);
    box.append(button);
  };
  if (start) group('← '+(start-11)+'–'+start,start-12);
  for (let i=start;i<Math.min(start+12,pages.length);++i) {
    const button=node('button',i+1), thumb=document.createElement('img');
    thumb.alt='';
    thumb.src=sourceFor(section,i);
    thumbnails.push(thumb.src);
    button.prepend(thumb);
    if (current===i+1) button.setAttribute('aria-current','page');
    button.onclick=()=>{ turn(i+1);el('overview').focus(); };
    box.append(button);
  }
  if (start+12<pages.length) group((start+13)+'–'+Math.min(start+24,pages.length)+' →',start+12);
  box.scrollTo(0,0);
}
el('overview').onclick=()=>el('thumbs').hidden?overview(12*Math.floor((current-1)/12)):closeOverview();
el('focus').onclick=()=>{
  el('focus').setAttribute('aria-pressed',String(document.body.classList.toggle('reading')));
  if (document.body.classList.contains('reading')) {
    scrollTo(0,0);
    requestAnimationFrame(()=>detailAt(.55,.5));
  } else el('reader').scrollIntoView();
};
el('jump').oninput=()=>turn(Number(el('jump').value));
el('back').hidden=!embedded;
el('back').onclick=()=>parent.postMessage({guide:'close'},'*');
if (args.has('native')) for (const id of ['link','originalGuide']) el(id).onclick=e=>{
  e.preventDefault();
  parent.postMessage({guide:'source',id:sourceId()},'*');
};
el('list').onclick=()=>{
  closeOverview();
  const key=selected.id;
  clearPreview();
  selected=null;
  const portrait=el('portrait').querySelector('img');
  if (portrait) URL.revokeObjectURL(portrait.src);
  el('portrait').replaceChildren();
  if (cataloguePending) drawCards();
  view(false);
  el('cards').querySelector('[data-id="'+key+'"]')?.focus();
};
el('less').onclick=()=>zoom(scale-25);
el('more').onclick=()=>zoom(scale+25);
el('scale').onclick=()=>zoom(100);
el('prev').onclick=()=>turn(current-1);
el('next').onclick=()=>turn(current+1);
el('page').onchange=()=>turn(Number(el('page').value));
function magnify(big) {
  el('sheet').classList.toggle('big',big);
  el('magnify').textContent=t(big?'fit':'magnify');
  el('magnify').setAttribute('aria-pressed',String(big));
  if (big) requestAnimationFrame(()=>el('sheet').scrollLeft=(el('sheet').scrollWidth-el('sheet').clientWidth)/2);
}
el('magnify').onclick=()=>magnify(!el('sheet').classList.contains('big'));
function detailAt(x,y) {
  const window=el('lens').querySelector('div');
  window.scrollTo(x*window.scrollWidth-window.clientWidth/2,y*window.scrollHeight-window.clientHeight/2);
}
el('picture').onload=()=>{
  const picture=el('picture');
  const wide=picture.naturalWidth>=picture.naturalHeight*1.25;
  el('lens').classList.toggle('wide',wide);
  if (wide) {
    const detail=el('lens').querySelector('img');
    detail.onload=()=>detailAt(.55,.5);
    detail.src=image;
  }
};
el('picture').onclick=event=>{
  if (!el('lens').offsetWidth) return;
  const box=el('picture').getBoundingClientRect();
  detailAt((event.clientX-box.left)/box.width,(event.clientY-box.top)/box.height);
};
el('find').oninput=drawCards;
for (const select of filters) select.onchange=()=>{
  select.classList.toggle('on',!!select.value);
  drawCards();
};
el('clear').onclick=()=>{
  el('find').value='';
  for (const select of filters) {
    select.value='';
    select.classList.remove('on');
  }
  drawCards();
  el('find').focus();
};
el('module').onchange=()=>{
  introducing=true;
  show();
};
el('lang').onchange=()=>{
  locale=el('lang').selectedIndex;
  translate();
  const studioLanguage=el('lang').value;
  try { localStorage.setItem('lesson-language',studioLanguage); } catch {}
  if (window!==parent) parent.postMessage({studioLanguage},'*');
};
window.addEventListener('message',event=>{
  if (parent===window || event.source!==parent) return;
  const next=Object.keys(languages).indexOf(event.data?.studioLanguage);
  if (next<0 || next===locale) return;
  locale=next;
  translate();
});
el('picture').onerror=()=>{el('picture').alt=t(bundled.has(section)?'unavailable':'error');};
options('lang',Object.entries(languages),Object.keys(languages)[locale]);
view(false);
zoom(args.get('zoom'));
if (typeof includedPages !== 'undefined') {
  const sections=new Map(Object.entries(includedPages).map(([key,count])=>[key,Array(count)]));
  book={sections,keys:new Set([...sections.keys()].map(k=>k.split('/')[0]))};
}
translate();
readResources().catch(()=>{});
// A link such as ?view=guides&robot=simple-sugo-standard opens one robot, or one version of it.
let wanted;
try { wanted=new URLSearchParams(parent.location.search).get('robot'); } catch {}
const linked=wanted && items.find(item=>item.profiles.some(p=>p.id===wanted));
if (linked) {
  card(linked,linked.profiles.find(p=>p.id===wanted)).click();
}
if (window!==parent) parent.postMessage({guide:'ready'},'*');
storedPack().then(async file=>{
  if (file && !book) {
    const saved=await readPack(file);
    if (!book) {book=saved;translate();}
  }
}).catch(()=>{});
document.addEventListener('keydown',event=>{
  if (el('printOptions').open) return;
  // The keyboard shortcut prints the guide's own frame too.
  if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.code==='KeyP') {
    event.preventDefault();
    window.print();
    return;
  }
  if (el('largeDrawing').open || el('report').open || el('partCard').open) return;
  if (event.key==='Escape') {
    if (!el('zoomMenu').hidden && el('guideZoom').open) {
      el('guideZoom').open=false;
      el('zoomMenu').focus({preventScroll:true});
      return;
    }
    if (el('sure').open) {
      el('sure').open=false;
      el('sure').querySelector('summary').focus({preventScroll:true});
      return;
    }
    if (!el('thumbs').hidden) closeOverview();
    else if (document.body.classList.contains('reading')) el('focus').click();
    else if (selected && !el('projects').hidden) {
      selectTab(el('buildTab'));
      el('buildTab').focus();
      return;
    }
    else if (selected && !el('reader').hidden && courses.has(section)) el('toSteps').click();
    else if (selected) el('list').click();
    else if (embedded) el('back').click();
  }
  if (!selected || el('instructions').hidden || /INPUT|SELECT/.test(event.target.tagName)) return;
  if (!el('about').hidden) {
    if (event.key==='ArrowRight') el('startBuild').click();
    return;
  }
  const stepMode=!el('workshop').hidden;
  if (!stepMode && el('reader').hidden) return;
  if (event.key==='ArrowRight') el(stepMode?'stepNext':'next').click();
  if (event.key==='ArrowLeft') el(stepMode?'stepPrev':'prev').click();
});
document.addEventListener('click',event=>{
  const zoom=el('guideZoom');
  if (!el('zoomMenu').hidden && zoom.open && !zoom.contains(event.target)) zoom.open=false;
});
