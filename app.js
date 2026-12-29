'use strict';
const D=window.DATA,$=s=>document.querySelector(s),N=new Map(D.nodes.map(n=>[n.id,n]));
const INK='#17120f',WINE='#cc3a2c',GOLD='#17120f',GREY='#a67f5e',BLUE='#2850b8',IVORY='#f4d9bc';
const SERIF='"Instrument Serif","Iowan Old Style",Georgia,serif',SANS='"Inter Tight","Helvetica Neue",Arial,sans-serif';
/* lines of the selected writer: to those they name, from those who name them */
const NAMES='rgba(204,58,44,.8)',NAMED='rgba(23,18,15,.7)';
const GC=['#a82040','#b08020','#0098f8','#2850b8','#00b890','#b868b8'];
const YC=['#e39a1f','#dd6b2a','#c93a3f','#a02466','#6f2480','#432777','#17184d'],YN=['1901–1920','1921–1940','1941–1960','1961–1980','1981–2000','2001–2020','2021–2026'],NONE='#a08c7a';
const RC={'African & Middle Eastern':'#440000','Asian':'#0099ff','British & Irish':'#0000cc','Classical antiquity':'#660088','French':'#bb0055','German-language':'#001155','Latin American & Caribbean':'#dd55cc','Nordic':'#116688','North American':'#ff4400','Russian & East European':'#8822ff','Southern European':'#005500','Other':NONE};
const GN=['Group A','Group B','Group C','Group D','Group E','Group F'];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const SH={'Dante Alighieri':'Dante','Murasaki Shikibu':'Murasaki','Augustine of Hippo':'Augustine','Thomas Aquinas':'Aquinas','Inca Garcilaso de la Vega':'Inca Garcilaso','Lady Gregory':'Lady Gregory'};
const sf=n=>{if(SH[n.n]||n.t==='Asian'&&/^(Shi|Cao|Wu|Pu|Luo|Zheng|Sima|Shen) /.test(n.n))return SH[n.n]||n.n;const p=n.n.replace(/ of Hippo$/,'').split(' ');if(p.length<2)return n.n;if(['Mo','Li','Du','Gao','Han','Bai','Lao','Zhang','Lu','Yuan'].includes(p[0]))return n.n;
  for(const w of ['García','Vargas','von','de','Le','du','Martin'])if(p.includes(w)&&p.indexOf(w)>0)return (w==='von'||w==='de')?p[p.length-1]:p.slice(p.indexOf(w)).join(' ');return p[p.length-1]};
const status=n=>n.y?'laureate':(n.d||9999)>1901?'never':'before';
const st={mode:'references',year:2026,speech:true,onceIn:{map:true},get once(){return !!this.onceIn[this.mode==='map'?'map':'references']},set once(v){this.onceIn[this.mode==='map'?'map':'references']=v},lau:false,trad:'',by:'base',size:'in',group:null,sel:null,hover:null};
/* colour scheme: [key, colour, label] rows, and the key each writer falls under */
const scheme=()=>st.by==='year'?[...YN.map((t,i)=>[''+i,YC[i],t]),['none',NONE,'Never won the prize']]:st.by==='region'?Object.keys(RC).map(t=>[t,RC[t],t]):people()?[['laureate',WINE,'Laureate'],['never',GOLD,'Never received the prize'],['before',GREY,'Died before 1901']]:GN.map((g,i)=>[''+i,GC[i],g]);
const keyOf=n=>st.by==='year'?(n.y?''+Math.min(6,Math.floor((n.y-1901)/20)):'none'):st.by==='region'?n.t:people()?status(n):''+n.sc;
/* References and Map show the same people under the same colours */
const people=()=>st.mode==='references'||st.mode==='map';
/* world map in a 1000-wide plane; circles are pulled to their birthplace and pushed off one another */
const proj=d3.geoNaturalEarth1().rotate([-11,0]).fitWidth(1000,{type:'MultiPoint',coordinates:[[-169,0],[-168.9,0],[190.9,0],[11,-57],[11,83]]}),gp=d3.geoPath(proj),LAND=new Path2D(gp({type:'GeometryCollection',geometries:WORLD.map(c=>({type:'MultiPolygon',coordinates:c}))})),TOP=proj([11,80])[1],BOT=proj([11,-56])[1];
const mapScale=()=>st.mode==='map'?Math.min(3,Math.sqrt(T.k)):Math.sqrt(T.k);let spreadK=0;
function spread(){spreadK=T.k;const z=mapScale()/T.k,g=.45/T.k;sim.force('collide').radius(n=>n.r*z+g)}
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const cv=$('#c'),ctx=cv.getContext('2d');let W=0,H=0,T=d3.zoomIdentity,nodes=[],links=[],sim=null,adj=new Map(),anchors=[],framed=false;
const pos=new Map();

/* ---------- which references are visible */
const vis=e=>e.y<=st.year&&(st.speech||e.k==='L');
function counts(){const m=new Map();for(const e of D.edges)if(vis(e)){if(!m.has(e.t))m.set(e.t,new Set());m.get(e.t).add(e.s)}return m}
let K=new Map(),O=new Map();const kn=id=>K.get(id)?.size||0,on_=id=>O.get(id)?.size||0;
/* how many writers each laureate names */
function naming(){const m=new Map();for(const e of D.edges)if(vis(e)){if(!m.has(e.s))m.set(e.s,new Set());m.get(e.s).add(e.t)}return m}
/* References circles: a = named by, b = names others (own unit, since one laureate can name 82) */
const sizes=id=>({a:area(id,5.2,2.4),b:on_(id)?2.7*Math.sqrt(on_(id)):1.6}),outward=()=>st.mode==='references'&&st.size==='out';

/* circle area is proportional to the number of laureates who name the writer; z is the small dot for none */
const area=(id,u,z)=>kn(id)?u*Math.sqrt(kn(id)):z;
function build(){
  K=counts();O=naming();const old=new Map(nodes.map(n=>[n.id,n]));nodes.forEach(n=>pos.set(st.last+n.id,[n.x,n.y]));
  const same=st.last===st.mode;st.last=st.mode;nodes=[];links=[];anchors=[];
  const mk=(id,r,o={})=>{const p=pos.get(st.mode+id);const n={id,d:N.get(id),r,...o};if(same&&old.has(id)){const q=old.get(id);n.x=q.x;n.y=q.y;n.vx=q.vx;n.vy=q.vy}else if(p){n.x=p[0];n.y=p[1]}nodes.push(n);return n};
  if(st.mode==='references'){
    const min=st.once||K.size<60?1:2,on=new Set(),seen=new Set();
    if(st.lau)for(const e of D.edges)if(vis(e))on.add(e.s);
    for(const e of D.edges)if(vis(e)&&(!st.lau||N.get(e.t).y)&&(kn(e.t)>=min||N.get(e.t).y||e.t===st.sel||e.s===st.sel)){on.add(e.s);on.add(e.t);const k=e.s+e.t;if(!seen.has(k)){seen.add(k);links.push({source:e.s,target:e.t,v:1})}}
    for(const l of links)l.mutual=seen.has(l.target+l.source);links.sort((a,b)=>a.mutual-b.mutual);
    for(const id of on){const s=sizes(id);mk(id,st.size==='out'?s.b:s.a,s)}
  }else if(st.mode==='map'){
    const on=new Set(),seen=new Set();
    for(const n of D.nodes)if(n.xy&&kn(n.id)&&(!st.lau||n.y)&&(st.once||kn(n.id)>1||n.id===st.sel))on.add(n.id);
    for(const e of D.edges)if(vis(e)&&on.has(e.s)&&on.has(e.t)&&!seen.has(e.s+e.t)){seen.add(e.s+e.t);links.push({source:e.s,target:e.t,v:1})}
    for(const l of links)l.mutual=seen.has(l.target+l.source);
    for(const id of on){const [hx,hy]=proj(N.get(id).xy),n=mk(id,area(id,2.1,0),{hx,hy});if(n.x===undefined){n.x=hx;n.y=hy}}
  }else{
    const lec=D.nodes.filter(n=>n.sc!==undefined&&n.y<=st.year),r=n=>area(n.id,7.5,3.6),on=new Set(lec.map(n=>n.id));
    if(st.mode==='similarity'){
      const gs=GN.map((_,i)=>i);anchors=gs.map(i=>({x:Math.cos(i/6*6.283-2.6)*330,y:Math.sin(i/6*6.283-2.6)*230,label:GN[i],g:i}));
      lec.forEach(n=>mk(n.id,r(n),{g:n.sc}));
      for(const e of D.sim)if(on.has(e.s)&&on.has(e.t))links.push({source:e.s,target:e.t,v:e.v});
      for(const e of D.aff)if(on.has(e.s)&&on.has(e.t)){const l=links.find(l=>(l.source===e.s&&l.target===e.t)||(l.source===e.t&&l.target===e.s));if(l)l.far=1;else links.push({source:e.s,target:e.t,v:e.v,far:1})}
    }
  }
  adj=new Map(nodes.map(n=>[n.id,new Set()]));for(const l of links){adj.get(l.source).add(l.target);adj.get(l.target).add(l.source)}
  if(sim)sim.stop();
  sim=d3.forceSimulation(nodes).alphaDecay(same?.03:.012).velocityDecay(.45).on('tick',tick);
  sim.force('collide',d3.forceCollide(n=>st.mode==='references'?Math.max(n.a*1.5,n.b)+4:n.r+9).strength(.8));
  if(st.mode==='references')sim.force('link',d3.forceLink(links).id(n=>n.id).distance(70).strength(l=>.5/Math.sqrt(Math.min(adj.get(l.source.id).size,adj.get(l.target.id).size)||1))).force('charge',d3.forceManyBody().strength(n=>-150-n.a*n.a*2.6).distanceMax(900)).force('x',d3.forceX(0).strength(W>H?.035:.09)).force('y',d3.forceY(0).strength(W>H?.085:.05));
  else if(st.mode==='similarity')sim.force('link',d3.forceLink(links).id(n=>n.id).distance(80).strength(l=>l.source.g===l.target.g?.1:.01)).force('charge',d3.forceManyBody().strength(-160)).force('x',d3.forceX(n=>anchors[n.g].x).strength(.14)).force('y',d3.forceY(n=>anchors[n.g].y).strength(.14));
  else if(st.mode==='map'){sim.alphaDecay(.05).force('link',d3.forceLink(links).id(n=>n.id).strength(0)).force('x',d3.forceX(n=>n.hx).strength(n=>Math.min(.8,.1+.06*kn(n.id)))).force('y',d3.forceY(n=>n.hy).strength(n=>Math.min(.8,.1+.06*kn(n.id)))).force('collide',d3.forceCollide().strength(.7).iterations(2));framed=false;fit();spread()}
  zoom.scaleExtent(st.mode==='map'?[.3,60]:[.15,8]);
  if(!same){framed=false;sim.tick(reduce?400:40)}
  if(reduce){if(same)sim.tick(120);sim.stop();fit();draw()}
  ui();
}
function tick(){if(!framed)fit();draw()}
function fit(){ if(!nodes.length||!W)return;if(st.mode==='map'){const open=!$('#panel').hidden,wide=W>760,l=wide?270:0,r=wide?(open?410:20):0,t=wide?6:open?6:$('#side').offsetHeight+12,b=wide?10:open?H*.62+6:$('#legend').offsetHeight+16,w=W-l-r,h=Math.max(60,H-t-b),k=wide?Math.min(w/1000,h/(BOT-TOP)):h/(BOT-TOP),cx=wide?500:proj([15,0])[0];
    T=d3.zoomIdentity.translate(l+w/2-k*cx,t+h/2-k*(TOP+BOT)/2).scale(k);cv.__zoom=T;if(sim&&sim.force('collide')&&Math.abs(k/spreadK-1)>.05)spread();return}
  const pw=!$('#panel').hidden&&W>760?400:0,m=W>760?70:30,lp=W>760&&W-pw<1250?230:0,top=W>760?20:$('#panel').hidden?$('#side').offsetHeight+16:16,F=W<=760&&!$('#panel').hidden&&adj.has(st.sel)?nodes.filter(n=>n.id===st.sel||adj.get(st.sel).has(n.id)):nodes,an=F===nodes?anchors:[],
  xs=F.map(n=>n.x).concat(an.map(a=>a.x)),ys=F.map(n=>n.y).concat(an.map(a=>a.y*1.3)),bot=W>760?40:$('#panel').hidden?$('#legend').offsetHeight+24:H*.62+16,a=d3.min(xs),b=d3.max(xs),c=d3.min(ys),d=d3.max(ys),
  k=Math.min((W-pw-lp-2*m)/(b-a||1),Math.max(40,H-top-bot-20)/(d-c||1),1.6);T=d3.zoomIdentity.translate(lp+(W-pw-lp)/2-k*(a+b)/2,top+(H-top-bot)/2-k*(c+d)/2).scale(k);cv.__zoom=T}
const zoom=d3.zoom().scaleExtent([.15,8]).on('zoom',e=>{T=e.transform;if(e.sourceEvent)framed=true;if(st.mode==='map'&&sim&&Math.abs(T.k/spreadK-1)>.08){spread();if(reduce)sim.alpha(.6).tick(60);else sim.alpha(.5).restart()}draw()});

/* ---------- drawing */
function dimmed(n){const f=st.hover||st.sel;if(f&&adj.has(f)&&n.id!==f&&!adj.get(f).has(n.id))return true;
  if(people()&&st.trad&&n.d.t!==st.trad&&!(f))return true;if(st.group!==null&&keyOf(n.d)!==st.group)return true;return false}
function draw(){
  const dpr=devicePixelRatio||1,f=st.hover||st.sel;ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,W,H);
  const X=n=>T.applyX(n.x),Y=n=>T.applyY(n.y),z=mapScale();
  if(st.mode==='map'){ctx.save();ctx.translate(T.x,T.y);ctx.scale(T.k,T.k);ctx.fillStyle='#e6bf97';ctx.fill(LAND);ctx.lineWidth=.8/T.k;ctx.strokeStyle=IVORY;ctx.stroke(LAND);ctx.restore()}
  ctx.lineWidth=1;for(const l of links){const a=l.source,b=l.target,on=f&&(a.id===f||b.id===f);if(st.mode==='map'&&(l.mutual||!on))continue;if(f&&adj.has(f)&&!on){ctx.strokeStyle='rgba(110,70,45,.05)'}else ctx.strokeStyle=on&&st.mode==='references'?(f!==st.sel?'rgba(110,70,45,.7)':a.id===f?NAMES:NAMED):on||l.far?'rgba(204,58,44,.6)':st.mode==='similarity'?`rgba(110,70,45,${Math.max(.05,l.v*.5)})`:'rgba(110,70,45,.16)';if(l.mutual&&(!f||!adj.has(f)||on))ctx.strokeStyle=BLUE;ctx.lineWidth=l.mutual?2.5:l.far&&!f?2:1;ctx.beginPath();ctx.moveTo(X(a),Y(a));ctx.lineTo(X(b),Y(b));ctx.stroke()}
  const col=new Map(scheme().map(r=>[r[0],r[1]])),dm=new Map(nodes.map(n=>[n,dimmed(n)]));
  for(const n of nodes){const r=n.r*z,c=col.get(keyOf(n.d));ctx.globalAlpha=dm.get(n)?.13:1;ctx.beginPath();ctx.arc(X(n),Y(n),r,0,7);
    const early=people()&&n.d.y&&n.d.y>st.year;ctx.fillStyle=early?IVORY:c;ctx.fill();ctx.lineWidth=st.mode==='map'?(early?1.5:.8):early?2:1.5;ctx.strokeStyle=early?c:n.id===st.sel?INK:IVORY;ctx.stroke()}
  ctx.globalAlpha=1;if(st.mode==='map')for(const l of links)if(l.mutual&&(!f||!adj.has(f)||l.source.id===f||l.target.id===f)){ctx.strokeStyle=BLUE;ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(X(l.source),Y(l.source));ctx.lineTo(X(l.target),Y(l.target));ctx.stroke()}
  const boxes=[];
  if(anchors.length){ctx.textAlign='center';ctx.textBaseline='middle';ctx.font=`${W>760?26:19}px ${SERIF}`;
    for(const a of anchors){const mem=nodes.filter(n=>n.g===a.g);let x=T.applyX(a.x),y=T.applyY(a.y);
      if(st.mode==='similarity'){if(!mem.length)continue;x=T.applyX(d3.mean(mem,n=>n.x));y=d3.min(mem,n=>Y(n)-n.r*z)-16}
      const w=ctx.measureText(a.label).width;x=Math.max(w/2+8,Math.min(W-w/2-8,x));y=Math.max(14,y);ctx.lineWidth=5;ctx.strokeStyle=IVORY;ctx.strokeText(a.label,x,y);ctx.fillStyle=INK;ctx.fillText(a.label,x,y);boxes.push([x-w/2,y-10,x+w/2,y+10])}}
  ctx.textAlign='center';ctx.textBaseline='alphabetic';
  const sorted=[...nodes].sort((a,b)=>(b.id===f)-(a.id===f)||dm.get(a)-dm.get(b)||b.r-a.r);let drawn=0;
  for(const n of sorted){if(dm.get(n))break;if(st.mode==='map'&&!f&&kn(n.id)*T.k*T.k<7)continue;const big=n.id===f,r=n.r*z,s=big?17:Math.max(12,Math.min(20,9+r*.55)),x=X(n);let y=Y(n)+r+s*.95;if(x<-50||x>W+50||y<0||y>H+20)continue;
    ctx.font=s>=14?`${s*1.25}px ${SERIF}`:`${s}px ${SANS}`;const t=big?n.d.n:sf(n.d),w=ctx.measureText(t).width,bx=()=>[x-w/2-2,y-s*.8,x+w/2+2,y+s*.25],hit=b=>boxes.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]);let b=bx();
    if(!big&&hit(b)){y=Y(n)-r-s*.35;b=bx();if(hit(b))continue}boxes.push(b);ctx.lineWidth=3.5;ctx.strokeStyle='rgba(244,217,188,.9)';ctx.lineJoin='round';ctx.strokeText(t,x,y);ctx.fillStyle=INK;ctx.fillText(t,x,y);if(++drawn>220)break}
}
function pick(ev){const [x,y]=d3.pointer(ev,cv),z=mapScale(),m=st.mode==='map'?5:12;let best=null,bd=1e9;for(const n of nodes){const d=Math.hypot(T.applyX(n.x)-x,T.applyY(n.y)-y);if(d<Math.max(n.r*z+(m<12?1:4),m)&&d<bd){bd=d;best=n}}return best}

/* ---------- panels */
const plural=(n,w)=>`${n} ${w}${n===1?'':'s'}`,btn=id=>`<button class="link" data-id="${id}">${esc(N.get(id).n)}</button>`;
const deep=e=>esc(e.u+'#:~:text='+e.f);
/* one line per person; the year and text link to the sentence */
const refs=(E,k)=>{const g=d3.group(E,e=>e[k]),a=(e,t)=>`<a href="${deep(e)}" target="_blank" rel="noopener">${t}</a>`,w=e=>e.k==='L'?'lecture':'banquet speech';
  return `<ul class="refs">${[...g].map(([id,v])=>`<li>${btn(id)}, ${v.length===1?a(v[0],v[0].y+' '+w(v[0])):v[0].y+' '+v.sort((x,y)=>x.k<y.k?-1:1).map(e=>a(e,w(e))).join(' and ')}</li>`).join('')}</ul>`};
const key=c=>st.mode==='references'?`<i style="background:${c}"></i>`:'';
function panel(){
  const p=$('#panel'),n=N.get(st.sel);if(!n){p.hidden=true;return}
  const yr=y=>y<0?-y+' BC':y,place=st.mode==='map'&&n.p?esc(n.p):'',life=!n.b?'':n.d?`${yr(n.b)}–${yr(n.d)}`:`born ${yr(n.b)}`,by=D.edges.filter(e=>e.t===n.id&&vis(e)).sort((a,b)=>a.y-b.y),of=D.edges.filter(e=>e.s===n.id&&vis(e)).sort((a,b)=>N.get(a.t).n.localeCompare(N.get(b.t).n));
  let h=`<button class="close" aria-label="Close">×</button><h2 tabindex="-1">${esc(n.n)}</h2><p>${[n.t,life].filter(Boolean).join(', ')}${place&&!n.pa&&n.b&&!n.d?` in ${place}.`:'.'}${place&&(n.pa||!n.b||n.d)?n.pa?` Birthplace uncertain, placed in ${place}.`:` Born in ${place}.`:''}<br>`;
  h+=`${n.y?`Won the Nobel Prize in <a href="${esc(n.u)}" target="_blank" rel="noopener">${n.y}</a>.${n.h?'':' No lecture or speech available.'}`:status(n)==='never'?'Never won the Nobel Prize.':'Died before the first prize in 1901.'}</p>`;
  if(n.sc!==undefined&&!people()){const s=D.sim.filter(e=>e.s===n.id||e.t===n.id).sort((a,b)=>b.v-a.v).slice(0,5);h+=`<h3>Most similar lectures</h3><ul class="refs">${s.map(e=>{const q=e.s===n.id?e.t:e.s;return `<li>${btn(q)}, ${N.get(q).y}</li>`}).join('')}</ul>`}
  if(by.length)h+=`<h3>Named by${key(NAMED)}</h3>${refs(by,'s')}`;
  if(of.length)h+=`<h3>Names${key(NAMES)}</h3>${refs(of,'t')}`;
  if(!by.length&&!of.length)h+='<p>No references in the years and texts shown.</p>';
  p.innerHTML=h;p.hidden=false;p.scrollTop=0;
}
function select(id,focus){if(id&&st.lau&&!N.get(id).y){st.lau=false;framed=false;refresh()}st.sel=id;st.hover=null;$('#tip').hidden=true;const h=id?'#'+id:' ';try{history.replaceState(null,'',id?h:location.pathname+location.search);}catch{}
  if(id&&(st.mode==='references'||st.mode==='map'&&kn(id))&&!adj.has(id))build();else if(id&&!adj.has(id)&&st.mode!=='list'){setMode('references');}
  panel();if(!framed||W<=760)fit();draw();if(focus&&id)$('#panel h2').focus()}
function legend(){
  const L=$('#legend'),has=new Set(nodes.map(n=>keyOf(n.d))),it=st.mode==='list'?[]:scheme().filter(r=>st.by==='base'&&!st.lau||st.mode==='similarity'&&st.by==='base'||has.has(r[0]));if(st.group!==null&&!it.some(r=>r[0]===st.group))st.group=null;
  L.innerHTML=it.map(([k,c,t])=>`<li><button data-k="${k}" aria-pressed="${st.group===k}"><i style="background:${c}"></i>${t}</button></li>`).join('')+(people()&&nodes.some(n=>n.d.y>st.year)?`<li><i style="border:2px solid ${st.by==='base'?WINE:INK}"></i>Named before winning</li>`:'')+(links.some(l=>l.mutual)?`<li><i class="ln" style="background:${BLUE}"></i>Laureates who name each other</li>`:'');
  $('#caption').textContent=st.mode==='map'?'Each circle is a writer named in a lecture or speech, placed at their birthplace. Where places are crowded the circles spread out, so zoom in for closer positions.':st.mode==='references'?'A line joins a laureate to each writer they name.':
    st.mode==='similarity'?'Graph of 63 lectures with edges informed by cosine similarity between lectures. Groups are formed with the Leiden clustering algorithm. Red lines denote the most similar lectures from different regions or languages that are at least twenty years apart.':'';
}
function list(){
  const r=D.nodes.filter(n=>kn(n.id)&&(!st.lau||n.y)&&(!st.trad||n.t===st.trad)&&(st.once||kn(n.id)>1)).sort((a,b)=>kn(b.id)-kn(a.id)||a.n.localeCompare(b.n));
  $('#list').innerHTML=`<table><thead><tr><th>Writer</th><th class="num">Laureates</th><th class="hidem">Region or language</th><th>Prize</th><th class="hidem">Named by</th></tr></thead><tbody>${r.map(n=>`<tr><td>${btn(n.id)}</td><td class="num">${kn(n.id)}</td><td class="hidem">${n.t}</td><td>${n.y||(status(n)==='never'?'Never':'Died before')}</td><td class="hidem">${[...K.get(n.id)].map(i=>esc(sf(N.get(i)))).join(', ')}</td></tr>`).join('')}</tbody></table>`;
}
function ui(){
  $('#yl').textContent=`1901–${st.year}`;$('#yr').value=st.year;$('#once').checked=st.once;
  document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===st.mode));
  const L=st.mode==='list',R=people();$('#list').hidden=!L;cv.hidden=L;$('#caption').hidden=L;$('#legend').hidden=L;$('#opts').hidden=$('#region').hidden=!(L||R);$('main').classList.toggle('listing',L);$('main').classList.toggle('mapping',st.mode==='map');$('#colorby').hidden=L;$('#sizeby').hidden=st.mode!=='references';{const c=$('#lau'),S=st.mode==='similarity';c.checked=S||st.lau;c.disabled=S;$('#laur').title=S?'Every lecture here is by a laureate':''}$('#by').innerHTML=`<option value="base">${R?'Prize status':'Group'}</option><option value="year">Year of prize</option><option value="region">Region or language</option>`;$('#by').value=st.by;legend();if(L)list();if(st.sel)panel();
}
function setMode(m){st.mode=m;st.group=null;if(m==='list'){sim?.stop();K=counts();ui()}else build()}
const refresh=()=>st.mode==='list'?(K=counts(),ui()):build();

/* ---------- events */
function size(){const b=$('main').getBoundingClientRect(),d=devicePixelRatio||1;W=b.width;H=b.height;cv.width=W*d;cv.height=H*d;if(!framed)fit();draw()}
d3.select(cv).call(zoom).on('dblclick.zoom',null);
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const n=pick(e),t=$('#tip');cv.style.cursor=n?'pointer':'grab';if((n?.id||null)!==st.hover){st.hover=n?.id||null;draw()}
  if(n){const k=kn(n.id);t.textContent=n.d.n+(st.mode==='map'?`, ${n.d.p}, named by ${plural(k,'laureate')}`:outward()&&on_(n.id)?`, names ${plural(on_(n.id),'writer')}`:st.mode==='references'?(k?`, named by ${plural(k,'laureate')}`:n.d.y?`, laureate ${n.d.y}`:''):`, ${n.d.y}${k?`, named by ${plural(k,'laureate')}`:''}`);t.hidden=false;const [x,y]=d3.pointer(e,cv);t.style.left=Math.min(x+14,W-t.offsetWidth-6)+'px';t.style.top=Math.max(4,y-34)+'px'}else t.hidden=true});
cv.addEventListener('pointerleave',()=>{st.hover=null;$('#tip').hidden=true;draw()});
cv.addEventListener('click',e=>{const n=pick(e);select(n?n.id:null)});
document.addEventListener('click',e=>{const b=e.target.closest('[data-id]');if(b){if(b.closest('#hits'))$('#q').value='';select(b.dataset.id,true)}else if(e.target.closest('.close'))select(null);else if(e.target.closest('.tabs button'))setMode(e.target.closest('button').dataset.mode);
  else if(e.target.closest('#legend button')){const v=e.target.closest('button').dataset.k;st.group=st.group===v?null:v;legend();draw()}if(!e.target.closest('.search'))hits([])});
$('#speech').onchange=e=>{st.speech=e.target.checked;refresh()};$('#once').onchange=e=>{st.once=e.target.checked;framed=false;refresh()};
$('#trad').innerHTML+=[...new Set(D.nodes.map(n=>n.t))].sort().map(t=>`<option>${t}</option>`).join('');$('#trad').onchange=e=>{st.trad=e.target.value;st.mode==='list'?list():draw()};
$('#lau').onchange=e=>{st.lau=e.target.checked;st.group=null;framed=false;if(st.lau&&st.sel&&!N.get(st.sel).y)select(null);refresh()};
/* resize in place, so everyone keeps their position */
$('#size').onchange=e=>{st.size=e.target.value;legend();const to=n=>st.size==='out'?n.b:n.a,go=t=>{for(const n of nodes)if(n.a!==undefined)n.r=n.r0+(to(n)-n.r0)*t;draw()};for(const n of nodes)n.r0=n.r;if(reduce)return go(1);const tm=d3.timer(ms=>{const t=Math.min(1,ms/450);go(d3.easeCubicInOut(t));if(t===1||st.mode!=='references'||nodes[0]?.r0===undefined)tm.stop()})};
$('#by').onchange=e=>{st.by=e.target.value;st.group=null;legend();if(!framed)fit();draw()};
let timer=null;const stop=()=>{clearInterval(timer);timer=null;$('#play').textContent='Play'};
$('#yr').oninput=e=>{stop();st.year=+e.target.value;refresh()};
$('#play').onclick=()=>{if(timer)return stop();if(st.year>=2026)st.year=1901;$('#play').textContent='Pause';refresh();const ys=[...new Set(D.edges.map(e=>e.y))].sort((a,b)=>a-b);timer=setInterval(()=>{const y=ys.find(v=>v>st.year);if(!y){st.year=2026;refresh();return stop()}st.year=y;refresh()},700)};
/* dice: a random writer from whoever the current view and filters can show */
$('#dice').onclick=()=>{const m=st.mode,citing=new Set(D.edges.filter(vis).map(e=>e.s)),
  ok=n=>n.id!==st.sel&&(m==='similarity'?n.sc!==undefined&&n.y<=st.year:(kn(n.id)||m==='references'&&citing.has(n.id))&&(!st.lau||n.y)&&(!st.trad||n.t===st.trad)),pool=D.nodes.filter(ok);
  if(!pool.length)return;hits([]);$('#q').value='';st.group=null;framed=false;select(pool[Math.floor(Math.random()*pool.length)].id);legend();
  if(!reduce)$('#dice svg').animate([{transform:'rotate(0)'},{transform:'rotate(360deg)'}],{duration:450,easing:'ease-out'})};
/* a small dip and spring when a button is pressed or the mouse moves onto it */
const pop=b=>{if(reduce)return;const h='inset 0 2px 4px rgba(23,18,15,.38),inset 0 -1px 0 rgba(255,255,255,.45)',o='0 2px 3px rgba(23,18,15,.22),inset 0 0 0 transparent';
  b.animate([{transform:'translateY(2px) scale(.96)',boxShadow:h},{transform:'translateY(2px) scale(.96)',boxShadow:h,offset:.25},{transform:'translateY(-1.5px) scale(1.03)',boxShadow:o,offset:.6},{transform:'none',boxShadow:'0 0 0 transparent,inset 0 0 0 transparent'}],{duration:380,easing:'ease-out'})};
document.querySelectorAll('.tabs button,#play,#dice').forEach(b=>{b.addEventListener('click',()=>pop(b),true);b.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&!(e.timeStamp-b.popped<600)){b.popped=e.timeStamp;pop(b)}})});   // the gap stops a loop at the button's edge
/* search */
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ø/g,'o').replace(/ł/g,'l').toLowerCase();let hl=[],hi=-1;
function hits(a,first=0){hl=a;hi=a.length?first:-1;paint();if(a.length&&!first)$('#hits').scrollTop=0}
/* the whole list, A to Z, until something is typed */
const ALL=[...D.nodes].sort((a,b)=>a.n.localeCompare(b.n)),open=()=>{const q=fold($('#q').value.trim());q?hits(D.nodes.filter(n=>fold(n.n).includes(q)).sort((a,b)=>b.k-a.k)):hits(ALL,-1)};
function paint(){const u=$('#hits');u.hidden=!hl.length;$('#q').setAttribute('aria-expanded',!!hl.length);u.innerHTML=hl.map((n,i)=>`<li role="option" id="h${i}" aria-selected="${i===hi}" data-id="${n.id}">${esc(n.n)}</li>`).join('');hi>=0?$('#q').setAttribute('aria-activedescendant','h'+hi):$('#q').removeAttribute('aria-activedescendant')}
$('#q').oninput=open;$('#q').onclick=()=>hl.length&&!$('#q').value?hits([]):open();$('#q').onblur=()=>hits([]);$('#hits').onmousedown=e=>e.preventDefault();
$('#q').onkeydown=e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(hl.length){hi=hi<0?(e.key==='ArrowDown'?0:hl.length-1):(hi+(e.key==='ArrowDown'?1:-1)+hl.length)%hl.length;paint();$('#h'+hi).scrollIntoView({block:'nearest'})}else open()}else if(e.key==='Enter'&&hl[hi]){const id=hl[hi].id;hits([]);e.target.value='';select(id,true)}else if(e.key==='Escape')hits([])};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&st.sel&&e.target.id!=='q')select(null)});
addEventListener('resize',size);
/* start */
const h0=decodeURIComponent(location.hash.slice(1)),m0=new URLSearchParams(location.search).get('view');if(N.has(h0))st.sel=h0;if(['similarity','map','list'].includes(m0))st.mode=m0;
addEventListener('hashchange',()=>{const h=decodeURIComponent(location.hash.slice(1));if(N.has(h))select(h)});
{const b=$('main').getBoundingClientRect();W=b.width;H=b.height}
st.mode==='list'?setMode('list'):build();size();
document.fonts&&Promise.all(['20px "Instrument Serif"','12px "Inter Tight"'].map(f=>document.fonts.load(f))).then(size,()=>{});
