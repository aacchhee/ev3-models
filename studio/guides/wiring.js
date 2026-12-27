// Keep the student's choices in this tab only, separately for every wiring variant.
const portMaps=new Map();
function wireSetup(profile) {
  const dialog=el('wiringDialog');
  const picks=portMaps.get(profile.id) || {};
  const rows=[];
  const sockets=node('div','');
  sockets.className='sockets';
  const pins={};
  const pinRow=(range)=>{
    const row=node('div','');
    for (const port of range) {
      const pin=node('span','');
      pin.append(node('b',port),node('small',''));
      pins[port]=pin;
      row.append(pin);
    }
    sockets.append(row);
  };
  pinRow('ABCD');
  sockets.append(node('strong','EV3'));
  pinRow('1234');
  const title=node('h2',t('wireQuestion'));
  title.id='wireQuestion';
  const close=node('button','×');
  close.setAttribute('aria-label',t('close'));
  close.onclick=()=>dialog.close();
  const header=node('div','');
  header.className='bar';
  header.append(title,close);
  const message=node('p','');
  message.id='wireStatus';
  message.setAttribute('role','status');
  const useGuide=node('button',t('wireDefault'));
  useGuide.id='useGuide';
  const scan=node('button',t('wireRead')), reset=node('button',t('wireReset'));
  scan.id='scanPorts';
  const tools=node('div',''), info=node('p','');
  tools.className='wireTools';
  let detected=null, reader;
  try {reader=parent.document.getElementById('studioFrame')?.contentWindow;} catch {}
  tools.append(useGuide);
  if (reader) tools.append(scan,reset);
  reset.hidden=true;
  info.textContent=reader?t('wireRecheck'):'';
  const type=id=>({1:'touch',7:'large',8:'medium',16:'touch',29:'color',30:'ultrasonic',
    32:'gyro',33:'infrared',126:'wireEmpty'})[id]||'wireUnknown';
  const matches=(port,socket)=>{
    const kind=profile.ports[port], found=type(detected[socket]);
    return kind===found || (kind==='motor' && ['large','medium'].includes(found));
  };
  const fields=node('div','');
  const columns=node('div','');
  columns.className='wireColumns';
  columns.append(node('b',t('wireGuide')),node('b',t('wireActual')));
  fields.append(columns);
  const output=node('section','');
  output.id='wirePython';
  const code=node('pre','');
  code.tabIndex=0;
  const copy=node('button',t('wireCopy'));
  copy.onclick=async()=>{
    try {
      await navigator.clipboard.writeText(code.textContent);
      copy.textContent=t('wireCopied');
    } catch {
      const range=document.createRange();
      range.selectNodeContents(code);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      copy.textContent=t('wireSelect');
    }
  };
  output.append(node('p',t('wirePython')),copy,code);
  for (const port of 'ABCD1234') {
    const kind=profile.ports[port];
    if (!kind) continue;
    const motor='ABCD'.includes(port), optional=profile.optional.includes(port);
    const side=profile.drive?.indexOf(port) ?? -1;
    const role=side<0?t(kind):t(side===0?'wireLeft':'wireRight');
    const variable=side<0?kind+'_'+port.toLowerCase():side===0?'left_motor':'right_motor';
    const select=node('select','');
    select.dataset.guidePort=port;
    select.append(new Option(optional?t('wireEmpty'):'—',''));
    for (const socket of motor?'ABCD':'1234') select.append(new Option(socket,socket));
    select.value=picks[port] || '';
    const row=node('label','');
    row.className='wireColumns';
    const label=port+' · '+role;
    row.append(node('span',label+(optional?' · '+t('optional'):'')),select);
    rows.push({port,role,variable,label,optional,select});
    fields.append(row);
  }
  function update() {
    const targets=new Map(), wrong=new Set();
    const missing=[], duplicates=new Set(), declarations=[], mapping=[];
    for (const {port,role,variable,label,optional,select} of rows) {
      const socket=select.value;
      picks[port]=socket;
      if (!socket && !optional) missing.push(label);
      if (socket) {
        if (detected && !matches(port,socket)) wrong.add(socket);
        if (targets.has(socket)) duplicates.add(socket);
        targets.set(socket,role);
      }
      const literal=socket ? (isNaN(socket)?JSON.stringify(socket):socket) : 'None';
      declarations.push(variable+' = '+literal);
      mapping.push('    '+JSON.stringify(port)+': '+variable+',');
    }
    portMaps.set(profile.id,picks);
    for (const [port,pin] of Object.entries(pins)) {
      pin.classList.toggle('occupied',detected?detected[port]!==126:targets.has(port));
      pin.classList.toggle('conflict',duplicates.has(port)||wrong.has(port));
      pin.lastChild.textContent=detected?t(type(detected[port])):duplicates.has(port)?'!':targets.get(port)||'–';
    }
    for (const {select} of rows) {
      select.setAttribute('aria-invalid',String(duplicates.has(select.value)||wrong.has(select.value)));
    }
    const errors=[...duplicates].map(port=>t('wireConflict').replace('{port}',port));
    if (wrong.size) errors.push(t('wireBad')+' '+[...wrong].join(', '));
    if (missing.length) errors.push(t('wireMissing')+' '+missing.join(', '));
    message.textContent=errors.join(' ') || t('wireReady');
    message.classList.toggle('conflict',duplicates.size+wrong.size>0);
    output.hidden=!!errors.length;
    copy.textContent=t('wireCopy');
    code.textContent=errors.length?'':['from models import robot_for','',...declarations,'',
      'ports = {',...mapping,'}', 'Build = robot_for('+JSON.stringify(profile.id)+', ports=ports)'].join('\n');
  }
  reset.onclick=()=>{
    detected=null;
    info.textContent=t('wireRecheck');
    reset.hidden=true;
    update();
  };
  scan.onclick=async()=>{
    scan.disabled=true;
    reset.onclick();
    try {
      detected=await reader.readBrickPorts?.();
      if (!detected) { info.textContent=t('wireFailed')+' '+t('wireRecheck'); return; }
      reset.hidden=false;
      info.textContent=t('wireScan');
      for (const row of rows) {
        const options=Object.keys(detected).filter(socket=>matches(row.port,socket));
        if (!row.select.value && options.length===1 &&
            rows.filter(other=>matches(other.port,options[0])).length===1) row.select.value=options[0];
      }
      update();
    } catch { info.textContent=t('wireFailed'); }
    finally {scan.disabled=false;}
  };
  fields.onchange=update;
  useGuide.onclick=()=>{
    for (const row of rows) row.select.value=row.port;
    update();
  };
  dialog.replaceChildren(header,node('p',profileName(profile)+' · '+t('note')),tools,info,sockets,fields,message,output);
  update();
  if (!dialog.open) dialog.showModal();
}
