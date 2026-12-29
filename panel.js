'use strict';
/* a writer's panel, shared by the map and the Facts page */
const D=window.DATA,$=s=>document.querySelector(s),N=new Map(D.nodes.map(n=>[n.id,n]));
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const status=n=>n.y?'laureate':(n.d||9999)>1901?'never':'before';
const btn=id=>`<button class="link" data-id="${id}">${esc(N.get(id).n)}</button>`;
const deep=e=>esc(e.u+'#:~:text='+e.f);
/* one line per person; the year and text link to the sentence */
const refs=(E,k)=>{const g=new Map();for(const e of E)g.has(e[k])?g.get(e[k]).push(e):g.set(e[k],[e]);const a=(e,t)=>`<a href="${deep(e)}" target="_blank" rel="noopener">${t}</a>`,w=e=>e.k==='L'?'lecture':'banquet speech';
  return `<ul class="refs">${[...g].map(([id,v])=>`<li>${btn(id)}, ${v.length===1?a(v[0],v[0].y+' '+w(v[0])):v[0].y+' '+v.sort((x,y)=>x.k<y.k?-1:1).map(e=>a(e,w(e))).join(' and ')}</li>`).join('')}</ul>`};
function writer(n,{mode,vis=()=>true,key=()=>'',none='No references.'}){
  const yr=y=>y<0?-y+' BC':y,place=mode==='map'&&n.p?esc(n.p):'',life=!n.b?'':n.d?`${yr(n.b)}–${yr(n.d)}`:`born ${yr(n.b)}`,by=D.edges.filter(e=>e.t===n.id&&vis(e)).sort((a,b)=>a.y-b.y),of=D.edges.filter(e=>e.s===n.id&&vis(e)).sort((a,b)=>N.get(a.t).n.localeCompare(N.get(b.t).n));
  let h=`<button class="close" aria-label="Close">×</button><h2 tabindex="-1">${esc(n.n)}</h2><p>${[n.t,life].filter(Boolean).join(', ')}${place&&!n.pa&&n.b&&!n.d?` in ${place}.`:'.'}${place&&(n.pa||!n.b||n.d)?n.pa?` Birthplace uncertain, placed in ${place}.`:` Born in ${place}.`:''}<br>`;
  h+=`${n.y?`Won the Nobel Prize in <a href="${esc(n.u)}" target="_blank" rel="noopener">${n.y}</a>.${n.h?'':' No lecture or speech available.'}`:status(n)==='never'?'Never won the Nobel Prize.':'Died before the first prize in 1901.'}</p>`;
  if(n.sc!==undefined&&mode!=='references'&&mode!=='map'){const s=D.sim.filter(e=>e.s===n.id||e.t===n.id).sort((a,b)=>b.v-a.v).slice(0,5);h+=`<h3>Most similar lectures</h3><ul class="refs">${s.map(e=>{const q=e.s===n.id?e.t:e.s;return `<li>${btn(q)}, ${N.get(q).y}</li>`}).join('')}</ul>`}
  if(by.length)h+=`<h3>Named by${key('in')}</h3>${refs(by,'s')}`;
  if(of.length)h+=`<h3>Names${key('out')}</h3>${refs(of,'t')}`;
  if(!by.length&&!of.length)h+='<p>'+none+'</p>';
  return h;
}
