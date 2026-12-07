const C={reviews:'#3fc6f0',prices:'#3ddc97',seo:'#9b7bff',marketing:'#ff8a4c',system:'#c9c9d6'};
const NAME={reviews:'Reviews',prices:'Prices',seo:'SEO copy',marketing:'Marketing',system:'Code check',all:'everyone'};
const POS={reviews:[110,120],prices:[490,120],seo:[110,340],marketing:[490,340],hub:[300,230]};
const ICON={reviews:'★',prices:'₹',seo:'¶',marketing:'↗'};
const $=s=>document.querySelector(s),NS='http://www.w3.org/2000/svg';
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
function h(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined&&text!==null)e.textContent=text;return e}

function build(){
  let s='<defs><pattern id="d" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#d8cfc7"/></pattern></defs><polygon points="300,36 584,230 300,424 16,230" fill="url(#d)"/>';
  [['reviews','prices'],['reviews','seo'],['prices','marketing'],['seo','marketing'],['reviews','hub'],['prices','hub'],['seo','hub'],['marketing','hub']].forEach(([a,b])=>{
    s+=`<line class="he" x1="${POS[a][0]}" y1="${POS[a][1]}" x2="${POS[b][0]}" y2="${POS[b][1]}"/>`});
  s+='<g class="hn" style="color:var(--ink)"><rect x="257" y="187" width="86" height="86" rx="22"/><g transform="translate(300,228)"><path d="M-17 -15 H-9 L-4 7 H12 L17 -7 H-8" fill="none" stroke="var(--ink)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-2" cy="16" r="3" fill="var(--ink)"/><circle cx="11" cy="16" r="3" fill="var(--ink)"/></g><text class="t" x="300" y="302" style="font-size:15px;fill:var(--ink)">E-COMMERCE</text></g>';
  ['reviews','prices','seo','marketing'].forEach((k,i)=>{const [x,y]=POS[k],bot=i>1;
    s+=`<g class="hn" id="n-${k}" style="color:${C[k]}"><rect x="${x-48}" y="${y-48}" width="96" height="96" rx="22"/><text class="ic" x="${x}" y="${y}">${ICON[k]}</text><text class="t" x="${x}" y="${bot?y+78:y-72}">${NAME[k]}</text><text class="s" id="s-${k}" x="${x}" y="${bot?y+98:y-54}">idle</text></g>`});
  $('#hub').innerHTML=s;
}
function fly(a,b,color){return new Promise(res=>{
  const c=document.createElementNS(NS,'circle');c.setAttribute('r',7);c.setAttribute('fill',color);c.style.filter=`drop-shadow(0 0 6px ${color})`;$('#hub').appendChild(c);
  const [x1,y1]=POS[a],[x2,y2]=POS[b],dur=reduce?0:800,t0=performance.now();
  (function f(t){const q=dur?Math.min((t-t0)/dur,1):1;c.setAttribute('cx',x1+(x2-x1)*q);c.setAttribute('cy',y1+(y2-y1)*q);if(q<1)requestAnimationFrame(f);else{c.remove();res()}})(t0)})}
const adj=new Set(['reviews-prices','reviews-seo','prices-marketing','seo-marketing']);
async function route(from,to,color){
  const src=from==='system'?'hub':from;
  if(to==='all'){await fly(src,'hub',color);await Promise.all(['reviews','prices','seo','marketing'].filter(k=>k!==from).map(k=>fly('hub',k,color)));return}
  if(src==='hub'||adj.has(src+'-'+to)||adj.has(to+'-'+src))return fly(src,to,color);
  await fly(src,'hub',color);await fly('hub',to,color);
}

let queue=Promise.resolve(),checks=[],runs=0,approved={},lastRes=null;
function logMsg(m){
  const d=h('div','m');d.style.setProperty('--c',C[m.from]);
  d.append(h('b','',NAME[m.from]+' → '+NAME[m.to]),h('p','',m.text));
  if(m.needs_reply)d.append(h('small','','waiting for a reply'));
  const L=$('#log');if(L.querySelector('.note'))L.innerHTML='';L.append(d);L.scrollTop=L.scrollHeight;
}
function chip(ev){checks.push(ev);const k={margin:'Margin',safety:'Safety',claims:'Claims',format:'Format'}[ev.kind];
  $('#checks').append(h('span','chip '+(ev.ok?'ok':'bad'),(ev.ok?'✓ ':'! ')+k+': '+ev.text))}

function fmt(v){
  if(v===null||v===undefined)return '';
  if(typeof v!=='object')return String(v);
  if(Array.isArray(v))return v.map(x=>'- '+fmt(x)).join('\n');
  return Object.entries(v).map(([k,x])=>k.replace(/_/g,' ')+':\n'+fmt(x)).join('\n\n');
}
function list(items){const u=h('ul');(items||[]).forEach(i=>u.append(h('li','',typeof i==='string'?i:fmt(i))));return u}
function field(label,node){const d=h('div');d.append(h('div','k',label),node);return d}
function counter(text,max){const n=(text||'').length;return h('span','cnt '+(n<=max&&n>0?'ok':'bad'),n+' / '+max+' characters')}
function card(key,title,body,copyText){
  const c=h('div','card'),head=h('div','ch');head.append(h('h3','',title));
  const cp=h('button','ghost','Copy');cp.onclick=async()=>{try{await navigator.clipboard.writeText(copyText);cp.textContent='Copied'}catch(e){cp.textContent='Select and copy'}setTimeout(()=>cp.textContent='Copy',1500)};
  const ap=h('button','ghost'+(approved[key]?' on':''),approved[key]?'Approved ✓':'Approve');
  ap.onclick=()=>{approved[key]=!approved[key];ap.className='ghost'+(approved[key]?' on':'');ap.textContent=approved[key]?'Approved ✓':'Approve'};
  head.append(cp,ap);c.append(head,...body);return c;
}
function render(r){
  $('#out').hidden=false;lastRes=r;approved={};
  const st=$('#stats');st.innerHTML='';
  [r.message_count+' messages between agents',r.llm_calls+' Gemini calls',r.elapsed_s+' seconds'].forEach(t=>st.append(h('span','stat',t)));
  const res=$('#res');res.innerHTML='';
  const pi=typeof r.price_info==='object'&&r.price_info?r.price_info:{};
  const priceBody=[h('div','big',r.price_inr?'₹'+r.price_inr:'No valid price'),
    h('div','note',r.price_inr?`Margin ${r.margin_pct}% after fees. ${r.price_ok?'Passed the minimum-margin check.':'FAILED the minimum-margin check, do not use.'}`:'The Prices agent did not give a valid number.')];
  if(pi.reasoning)priceBody.push(field('Why this price',h('div','',pi.reasoning)));
  if(pi.discount_room)priceBody.push(field('Room for a discount',h('div','',pi.discount_room)));
  res.append(card('price','Suggested price',priceBody,fmt(r.price_info)||('₹'+r.price_inr)));

  const rv=r.reviews;
  res.append(card('reviews','What customers say',typeof rv==='object'&&rv?[field('Praise',list(rv.praise)),field('Complaints',list(rv.complaints)),field('Safety',h('div',rv.safety&&!/^none/i.test(rv.safety)?'flag':'good',rv.safety||'none'))]:[h('pre','',fmt(rv))],fmt(rv)));

  const l=r.listing;
  res.append(card('listing','Product listing',typeof l==='object'&&l?[field('Title',(()=>{const d=h('div');d.append(h('div','',l.title),counter(l.title,80));return d})()),field('Bullet points',list(l.bullets)),field('Description',h('div','',l.description)),field('Search tags',(()=>{const t=h('div','tags');(l.tags||[]).forEach(x=>t.append(h('span','tag',x)));return t})())]:[h('pre','',fmt(l))],fmt(l)));

  const c=r.campaign;
  res.append(card('campaign','Marketing campaign',typeof c==='object'&&c?[field('Email subject',h('div','',c.email_subject)),field('Email body',h('pre','',c.email_body)),field('Social posts',list(c.social_posts)),field('Ad headline',(()=>{const d=h('div');d.append(h('div','',c.ad_headline),counter(c.ad_headline,30));return d})())]:[h('pre','',fmt(c))],fmt(c)));

  const ck=h('div','card');ck.append(h('div','ch').appendChild(h('h3','','Checks run by code')).parentNode);
  const seen={};checks.forEach(e=>seen[e.kind]=e);
  Object.values(seen).forEach(e=>{const d=h('div','chk');d.append(h('b',e.ok?'good':'flag',e.ok?'✓':'!'),h('span','',e.text));ck.append(d)});
  if(r.claims_flagged&&r.claims_flagged.length)ck.append(h('div','note','A person should check: '+r.claims_flagged.join(', ')));
  res.append(ck);
  $('#out').scrollIntoView({behavior:reduce?'auto':'smooth'});
}
function report(){
  const r=lastRes;if(!r)return;
  const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const names={price:'Suggested price',reviews:'What customers say',listing:'Product listing',campaign:'Marketing campaign'};
  const val={price:r.price_info||('₹'+r.price_inr),reviews:r.reviews,listing:r.listing,campaign:r.campaign};
  let body='<h1>EcomOrchestra Report</h1><p><em>Drafts for the seller to review. Nothing here has been published.</em></p>';
  body+=`<p><strong>Price:</strong> ₹${esc(r.price_inr)} (margin ${esc(r.margin_pct)}% after fees)</p>`;
  for(const k in names){
    const st=approved[k]?'(approved by the seller)':'(not yet approved)';
    body+=`<h2>${esc(names[k])} <small>${st}</small></h2><p style="white-space:pre-wrap">${esc(fmt(val[k]))}</p>`;
  }
  const chk=Object.values(checks.reduce((a,e)=>(a[e.kind]=e,a),{})).map(e=>`<li><strong>${e.ok?'OK':'FLAG'}:</strong> ${esc(e.text)}</li>`).join('');
  body+=`<h2>Checks run by code</h2><ul>${chk}</ul>`;
  const doc=`<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40"><head><meta charset="utf-8"><style>body{font-family:Calibri,Arial,sans-serif;line-height:1.5;color:#222}h1{color:#e8735a}h2{margin-top:20px;border-bottom:1px solid #ddd;padding-bottom:4px}</style></head><body>${body}</body></html>`;
  const a=h('a');a.href=URL.createObjectURL(new Blob([doc],{type:'application/msword'}));a.download='ecom-orchestra-report.doc';a.click();
}

function handle(ev){
  if(ev.type==='thinking'){$('#n-'+ev.agent).classList.add('think');$('#s-'+ev.agent).textContent='thinking…'}
  else if(ev.type==='deliverable'){$('#n-'+ev.agent).classList.remove('think');$('#s-'+ev.agent).textContent='done'}
  else if(ev.type==='message')queue=queue.then(async()=>{logMsg(ev);await route(ev.from,ev.to,C[ev.from])});
  else if(ev.type==='guardrail')queue=queue.then(()=>chip(ev));
  else if(ev.type==='error')$('#err').textContent='Error: '+ev.text;
  else if(ev.type==='done')queue=queue.then(()=>{if(ev.result.price_inr)$('#s-prices').textContent='₹'+ev.result.price_inr+' · '+ev.result.margin_pct+'%';render(ev.result)});
}
async function go(){
  $('#err').textContent='';$('#out').hidden=true;checks=[];$('#checks').innerHTML='';$('#log').innerHTML='<span class="note">Starting…</span>';
  ['reviews','prices','seo','marketing'].forEach(k=>{$('#s-'+k).textContent='idle';$('#n-'+k).classList.remove('think')});
  const nums=s=>s.split(',').map(x=>parseFloat(x)).filter(x=>!isNaN(x));
  const body={product:{name:$('#name').value,features:$('#feat').value.split(',').map(x=>x.trim()).filter(Boolean),cost_inr:parseFloat($('#cost').value),competitor_prices_inr:nums($('#comp').value)},reviews:$('#rev').value.split('\n')};
  if(!body.product.name||!(body.product.cost_inr>0)){$('#err').textContent='Please enter a product name and your cost.';return}
  $('#go').disabled=true;
  try{
    const res=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const reader=res.body.getReader(),dec=new TextDecoder();let buf='';
    for(;;){const {value,done}=await reader.read();if(done)break;buf+=dec.decode(value,{stream:true});
      let i;while((i=buf.indexOf('\n\n'))>=0){const ch=buf.slice(0,i);buf=buf.slice(i+2);if(ch.startsWith('data: '))handle(JSON.parse(ch.slice(6)))}}
    runs++;$('#runs').textContent=runs+(runs===1?' run today':' runs today');
  }catch(e){$('#err').textContent='Error: '+e.message}
  await queue;$('#go').disabled=false;
}
$('#file').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;const rd=new FileReader();
  rd.onload=()=>{let L=String(rd.result).split(/\r?\n/).map(x=>x.replace(/^"|"$/g,'').trim()).filter(Boolean);
    if(L.length&&/^(review|reviews|text|comment)s?$/i.test(L[0]))L.shift();$('#rev').value=L.join('\n')};rd.readAsText(f)});
$('#pick').onclick=()=>$('#file').click();$('#pick').onkeydown=e=>{if(e.key==='Enter')$('#file').click()};
$('#go').onclick=go;$('#dl').onclick=report;
(async()=>{build();const s=await (await fetch('/sample')).json();
  $('#name').value=s.product.name;$('#cost').value=s.product.cost_inr;$('#feat').value=s.product.features.join(', ');
  $('#comp').value=s.product.competitor_prices_inr.join(', ');$('#rev').value=s.reviews.join('\n')})();
