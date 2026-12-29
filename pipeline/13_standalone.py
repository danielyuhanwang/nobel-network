"""All pages in one self-contained file, for viewers that cannot load neighbouring files."""
import re
rd=lambda f:open('site/'+f).read(); js=lambda t:'<script>'+t.replace('</script','<\\/script')+'</script>'
h=rd('index.html'); art=lambda p:re.search(r'<article>.*?</article>',rd(p+'.html'),re.S)[0]
h=h.replace('<link rel="stylesheet" href="style.css">','<style>'+rd('style.css')+'\n.page{flex:1;min-height:0;overflow:auto}\nbody.reading :is(.hero,.bar,main,#time){display:none}</style>')
h=h.replace('<footer id="time">',f'<div class="page" id="page-method" tabindex="-1" hidden>{art("method")}</div>\n<div class="page" id="page-facts" tabindex="-1" hidden>{art("facts")}</div>\n<footer id="time">')
h=re.sub(r'<script src="([^"]+)"></script>',lambda m:js(rd(m[1])),h)
nav='''
function showPage(p,id,v){
  document.body.classList.toggle('reading',p!=='index');
  $('#page-method').hidden=p!=='method';$('#page-facts').hidden=p!=='facts';
  document.querySelectorAll('header nav a').forEach(a=>a.getAttribute('href')===p+'.html'?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  if(p==='index'){size();if(v&&st.mode!==v)setMode(v);if(id)select(id,true);else{select(null);framed=false;if(st.mode!=='references')setMode('references');fit();draw()}}else{$('#page-'+p).scrollTop=0;scrollTo(0,0);$('#page-'+p).focus({preventScroll:true})}
}
document.addEventListener('click',e=>{const a=e.target.closest('a'),m=a&&/^(index|method|facts)\\.html(?:\\?view=(\\w+))?(?:#(.+))?$/.exec(a.getAttribute('href'));if(m){e.preventDefault();showPage(m[1],m[3]&&decodeURIComponent(m[3]),m[2])}});
'''
h=h.replace('</body>',js(nav)+'\n</body>')
assert '<script src' not in h and 'href="style.css"' not in h
open('nobel-network.html','w').write(h)
