// The catalogue links here once. No external scripts, images, or embedded manuals.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
module.exports=(dist,links,pending)=>{
  const link=(name,url)=>{
    assert.equal(new URL(url).protocol,'https:');
    return '<a target="_blank" rel="noopener noreferrer" href="'+escape(url)+'">'+escape(name)+'</a>';
  };
  const groups=new Map();
  for (const {id,author,name,url,education} of links) {
    if (!groups.has(author)) groups.set(author,[]);
    const label=id.startsWith('fll-') ? name+' · '+id.slice(4) : name;
    groups.get(author).push('<li id="'+escape(id)+'">'+link(label,url)+(education?' · '+link('45544',education):'')+'</li>');
  }
  const sections=[...groups].map(([author,rows])=>'<section><h2>'+escape(author)+'</h2><ul>'+rows.join('')+'</ul></section>');
  const drafts=Object.entries(pending).sort((a,b)=>a[1].localeCompare(b[1],'en')).map(([id,name])=>
    '<li id="'+escape(id)+'">'+link(name,'https://github.com/aacchhee/ev3-models/tree/development/robots/'+encodeURIComponent(id))+'</li>');
  const html=fs.readFileSync(__dirname+'/page.html','utf8').replace('<!--sources-->',()=>sections.join('\n')).replace('<!--drafts-->',()=>drafts.join(''));
  fs.writeFileSync(dist+'/proprietary.html',html);
};
