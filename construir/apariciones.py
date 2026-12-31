# uso: python3 apariciones.py [ancho ...]
# Mide en la web de Framer qué piezas de los proyectos aparecen al bajar, por formato -> medidas/apariciones.json
import os, sys, json
from playwright.sync_api import sync_playwright
AQUI = os.path.dirname(os.path.abspath(__file__)); WEB = 'https://sparkly-sunflower-182359.framer.app'
JS = """document.addEventListener('DOMContentLoaded',()=>{window.__A=[...document.querySelectorAll('body *')].filter(e=>e.getClientRects().length&&e.getBoundingClientRect().width>8&&!e.closest('p,h1,h2')).map(e=>{const c=getComputedStyle(e);if(+c.opacity>.05||c.transform=='none')return 0;return e}).filter(Boolean)})"""
MED = """()=>__A.filter(e=>e.isConnected).map(e=>{const c=getComputedStyle(e),t=c.transform=='none'?0:+c.transform.split(',')[5].replace(')',''),r=e.getBoundingClientRect();return [r.left,r.top+scrollY-t,r.width,r.height].map(v=>Math.round(v*10)/10)})"""
FMT = {390: 'm', 810: 't', 1200: 'd', 1440: 'x'}
ruta = os.path.join(AQUI, 'medidas', 'apariciones.json')
R = json.load(open(ruta)) if os.path.exists(ruta) else {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME'), proxy={'server': os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else None)
    for w in map(int, sys.argv[1:] or FMT):
        for f in sorted(os.listdir(os.path.join(AQUI, '..', 'docs', 'projects'))):
            g = b.new_page(viewport={'width': w, 'height': 200}); g.add_init_script(JS); g.goto(f'{WEB}/projects/{f[:-5]}')
            R.setdefault(f[:-5], {})[FMT[w]] = (g.wait_for_timeout(1500), g.evaluate(MED))[1]; g.close()
    b.close()
json.dump(R, open(ruta, 'w'), separators=(',', ':'))
