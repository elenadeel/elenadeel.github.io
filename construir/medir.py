import os,sys,json
from playwright.sync_api import sync_playwright
BASE=os.environ.get("BASE","https://sparkly-sunflower-182359.framer.app");OUT=os.environ.get("OUT","/tmp/cl/m")
os.makedirs(OUT,exist_ok=True)
P=["/","/work","/about","/moodboard"]+["/projects/"+x for x in "inditex-social inditex-audiovisual barcelona tintoretto algo-se-cuece beata-pasta kaiku bocaminas modular-series".split()]
if len(sys.argv)>2: P=sys.argv[2].split(",")
JS='''()=>{const R=n=>Math.round(n*1000)/1000;const out=[];
let nb=0;const bl=new Map();const walk=(e,par=-1)=>{if(e.id=='__framer-badge-container'||e.tagName=='STYLE'||e.tagName=='SCRIPT')return;const s=getComputedStyle(e),r=e.getBoundingClientRect();if(s.display=='none'||s.visibility=='hidden')return;
let pos='';{let a=e;while(a&&a!==document.body){const p=getComputedStyle(a).position;if(p=='fixed'||p=='sticky'){pos=p[0].toUpperCase();break}a=a.parentElement}}
let op=1;{let a=e;while(a){op*=+getComputedStyle(a).opacity;a=a.parentElement}}
const b={x:R(r.x),y:R(r.y+scrollY),w:R(r.width),h:R(r.height)};b.par=par;{const c=e.closest('[data-framer-name]');b.cn=c?c.getAttribute('data-framer-name'):''}if(pos)b.pos=pos;if(op<.995)b.op=Math.round(op*1000)/1000;
const link=e.closest('a');if(link)b.href=link.getAttribute('href');
if(s.borderRadius!='0px')b.rad=s.borderRadius;
if(e.tagName=='IMG'||e.tagName=='VIDEO'){b.t=e.tagName;b.src=(e.currentSrc||e.src).split('?')[0].split('/').pop();b.fit=s.objectFit;b.op2=s.objectPosition;b.n=[e.naturalWidth||e.videoWidth,e.naturalHeight||e.videoHeight];if(e.tagName=='VIDEO')b.v=[e.autoplay,e.loop,e.muted,e.poster?1:0,e.controls];out.push(b);return}
if(e.tagName=='svg'||e.tagName=='CANVAS'){b.t=e.tagName;b.len=e.outerHTML.length;out.push(b);return}
if(/^(P|H1|H2|H3|H4|H5|H6)$/.test(e.tagName)){const q=getComputedStyle(e.querySelector('a,span')||e);b.t='T';b.txt=e.innerText;if(!bl.has(e.parentElement))bl.set(e.parentElement,bl.size);b.blk=bl.get(e.parentElement);{const rs=[];const go=n=>{for(const c of n.childNodes){if(c.nodeType==3){const q=getComputedStyle(c.parentElement);const a=c.parentElement.closest('a');rs.push([c.nodeValue,q.fontWeight,q.fontStyle,a&&e.contains(a)?a.getAttribute('href'):'',q.color,q.fontSize])}else if(c.tagName=='BR')rs.push(['BR']);else go(c)}};go(e);b.runs=rs}b.f=[s.fontSize,s.lineHeight,q.fontWeight,s.fontStyle,s.letterSpacing,q.color,s.textAlign,s.fontFeatureSettings=='normal'?'':'cv'].join(' ');out.push(b);return}
const bg=s.backgroundColor,bd=['Top','Right','Bottom','Left'].map(k=>parseFloat(s['border'+k+'Width']));
const aft=getComputedStyle(e,'::after');
const has=(bg!='rgba(0, 0, 0, 0)'&&bg!='transparent')||bd.some(x=>x)||(aft.content!='none'&&parseFloat(aft.borderBottomWidth)>0)||s.backgroundImage!='none';
if(has&&r.width&&r.height){b.t='B';b.bg=bg;if(bd.some(x=>x))b.bd=bd.join()+s.borderBottomColor;else if(parseFloat(aft.borderBottomWidth)>0)b.bd='A'+aft.borderBottomWidth+aft.borderBottomColor+aft.borderTopWidth;if(s.backgroundImage!='none')b.bi=s.backgroundImage;b.nm=e.getAttribute('data-framer-name')||'';b.ov=s.overflow;out.push(b);par=out.length-1}
else if(s.overflow!='visible'&&r.width&&(s.borderRadius!='0px'||e.querySelector(':scope>video,:scope>div>img,:scope>img')||(r.height<1000&&!e.querySelector('p')&&[...e.querySelectorAll('img,video')].some(q=>{const k=q.getBoundingClientRect();return k.left<r.left-.5||k.right>r.right+.5||k.top<r.top-.5||k.bottom>r.bottom+.5})))){b.t='C';b.nm=e.getAttribute('data-framer-name')||'';out.push(b);par=out.length-1}
for(const c of e.children)walk(c,par)};walk(document.querySelector('#main')||document.body);
return {H:document.documentElement.scrollHeight,main:out}}'''
w=int(sys.argv[1]);m=w<500
with sync_playwright() as p:
  b=p.chromium.launch(executable_path="/usr/bin/google-chrome",proxy=None if 'localhost' in BASE else {"server":os.environ["HTTPS_PROXY"]},args=["--no-sandbox"])
  for pa in P:
    c=b.new_context(reduced_motion=os.environ.get("RM"),viewport={"width":w,"height":800 if not m else 844},is_mobile=m,has_touch=m);g=c.new_page()
    try:
      g.goto(BASE+pa,wait_until="load",timeout=30000);g.wait_for_timeout(500);H=g.evaluate("document.documentElement.scrollHeight")
      y=0
      while y<H:g.evaluate(f"scrollTo(0,{y})");g.wait_for_timeout(130);y+=500
      g.add_style_tag(content="[data-framer-name^=\"Etiqueta \"],[data-framer-name=\"Marco título\"]{transform:none!important}");g.evaluate("scrollTo(0,0)");g.wait_for_timeout(int(os.environ.get("W","1000")))
      json.dump(g.evaluate(JS),open(f"{OUT}/{w}{pa.replace('/','_')}.json","w"),ensure_ascii=False)

    except Exception as x:print(w,pa,str(x)[:120])
    c.close()
