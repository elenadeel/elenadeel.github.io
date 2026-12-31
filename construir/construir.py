#!/usr/bin/env python3
"""Genera la web en docs/ a partir de las medidas del diseño (construir/medidas).

Cada página tiene un diseño por tamaño de pantalla:
  m móvil (<810)  t tablet (810-1199)  d ordenador (1200-1439)  x grande (>=1440)
Las posiciones se expresan como  a*ancho + b, así se adaptan entre medias.
"""
import json, os, html, re
A = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(A, '..', 'docs')
ANCHOS = {'m': (360, 390, 430, 600), 't': (810, 900, 1100), 'd': (1200, 1300), 'x': (1440, 1600, 1920)}
BASE = {'m': 390, 't': 810, 'd': 1200, 'x': 1440}
ARCH = json.load(open(f'{A}/archivos.json'))
PREV = json.load(open(f'{A}/vistas-previas.json'))
TITULO = 'Elenadeel | Art Director & Graphic Designer'
PROY = [  # orden del bucle "Siguiente proyecto"
 ('modular-series', 'Modular Series'), ('inditex-audiovisual', 'Inditex Audiovisual'), ('inditex-social', 'Inditex Social'),
 ('algo-se-cuece', 'Thermomix'), ('tintoretto', 'Tintoretto'), ('bocaminas', 'Bocaminas'), ('beata-pasta', 'Beata Pasta'),
 ('barcelona', 'Barcelona'), ('kaiku', 'Kaiku')]
SERVICIOS = {
 'Branding e Identidad visual': 'Creación y rediseño de sistemas gráficos para marcas. Mucho más que un logo, pero también un logo.',
 'Estrategia creativa para marcas': 'Investigación y análisis para dar con el concepto creativo que mejor comunique tu producto/marca.',
 'Dirección de arte': 'Diseño de universos visuales que dan forma a tus campañas, shootings y producciones.',
 'Contenido para redes sociales': 'Estrategia y plan de contenidos, con piezas estáticas y animadas pensadas ad hoc.',
 'Diseño editorial y packaging': 'Publicaciones, packaging, merchandising, etc.'}
TITULOS = json.load(open(f'{A}/titulos-moodboard.json'))
esc = html.escape

def num(v):
    s = f'{v:.3f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

class Nodo:
    def __init__(s, bs): s.b = bs; s.h = []; s.extra = ''
    def __getitem__(s, k): return s.b[1 if len(s.b) > 1 and MODO == 'm' else 0].get(k)
    def rect(s, a): return [b[a] for b in s.b]

MODO = 'd'
def leer(pag, modo):
    """Lista de nodos (cada uno con su medida en todos los anchos del tramo)."""
    ds = [json.load(open(f'{A}/medidas/{w}{pag}.json')) for w in ANCHOS[modo]]
    vistas, orden = [], None
    for d in ds:
        c, v = {}, {}
        for i, b in enumerate(d['main']):
            if b['nm' if 'nm' in b else 'cn'] == 'Variant 1' and b['t'] == 'B' and b['w'] == 14: continue
            if b['cn'] == 'Texto Scroll' or i == 0: continue
            if b['y'] >= d['H'] and not b.get('pos'): continue
            if b['t'] == 'T' and b['cn'].startswith('Créditos') and ' 11px ' in b['f']:  # Tintoretto: mismo interlineado que los demás proyectos
                b['y'] += b['h'] - 21.6; b['h'] = 21.6; b['f'] = '9px 10.8px 400 normal -0.18px rgb(69, 69, 69) start cv'
            k = (b['t'], b.get('src') or b.get('txt') or b.get('nm') or '')
            c[k] = c.get(k, 0) + 1; v[k + (c[k],)] = (i, b)
        vistas.append(v)
    ks = [k for k in vistas[0] if all(k in v for v in vistas)]
    falta = [k for v in vistas for k in v if k not in ks]
    if falta: print('  aviso', pag, modo, 'sin emparejar', set(falta))
    nodos, porind = [], {}
    for k in ks:
        n = Nodo([dict(v[k][1]) for v in vistas]); nodos.append(n); porind[vistas[0][k][0]] = n
        n.i = vistas[0][k][0]; n.p = porind.get(n.b[0]['par'])
    return nodos, [d['H'] for d in ds]

def expr(vals, modo):
    ws = ANCHOS[modo]
    a = (vals[-1] - vals[0]) / (ws[-1] - ws[0]); b = vals[0] - a * ws[0]
    if abs(a) < 0.0006: return num(vals[0]) + 'px'
    p = f'{a*100:.4f}'.rstrip('0').rstrip('.')
    if abs(b) < 0.03: return f'{p}cqw'
    return f'calc({p}cqw {"+" if b > 0 else "-"} {num(abs(b))}px)'

def caja(n, padre, modo, dx=None):
    r = {}
    for a, c in (('x', 'left'), ('y', 'top')):
        r[c] = expr([v - (q if padre else 0) for v, q in zip(n.rect(a), padre.rect(a) if padre else n.rect(a))], modo)
    r['width'] = expr(n.rect('w'), modo); r['height'] = expr(n.rect('h'), modo)
    return r

def est(d): return ';'.join(f'{k}:{v}' for k, v in d.items() if v is not None)

def color(c):
    m = re.findall(r'[\d.]+', c); 
    if len(m) == 4: return 'transparent' if float(m[3]) == 0 else f'rgba({",".join(m)})'
    return f'rgb({",".join(m)})'

def media(n, padre, modo, est_extra=''):
    f = ARCH[n['src']]; c = caja(n, padre, modo); ap = aparece(n)
    if n.b[0].get('rad') and n.b[0]['rad'] != '0px': c['border-radius'] = n.b[0]['rad']
    s = est(c)
    if n['t'] == 'VIDEO':
        ctl = n.b[0]['v'][4]
        return f'<video class="abs{ap}" style="{s}" data-src="/media/{f["f"]}" loop muted playsinline preload="none"{" controls" if ctl else ""}></video>'
    if f['f'].endswith('.svg'): return f'<img class="abs{ap}" style="{s}" src="/media/{f["f"]}" loading="lazy" alt="">'
    ss = ''
    if 's' in f: ss = f' srcset="/media/{f["s"]} 900w, /media/{f["f"]} {f["w"]}w" sizes="{round(max(n.rect("w")))}px"'
    return f'<img class="abs{ap}" style="{s}" src="/media/{f["f"]}"{ss} width="{f["w"]}" height="{f["h"]}" loading="lazy" decoding="async" alt="">'

def enlace(h):
    if not h or h == 'None': return h
    if h.startswith(('mailto', 'http')): return h
    if h.startswith('#'): return '#'
    s = h.lstrip('./'); 
    if not s: return '/'
    return '/' + s if s in ('work', 'about', 'moodboard') or s.startswith('projects/') else '/projects/' + s

def tramos(b):
    """Texto con sus negritas, cursivas, enlaces y saltos."""
    o = ''
    peso = fuente(b)[0].get('font-weight', '500')
    for r in b['runs']:
        if r[0] == 'BR' and len(r) == 1: o += '<br>'; continue
        t = esc(r[0], quote=False).replace('\n', '<br>')
        if r[1] != peso and int(r[1]) >= 600: t = f'<b>{t}</b>'
        elif r[1] != peso and not r[0].startswith('Activa el sonido'): t = f'<span style="font-weight:{r[1]}">{t}</span>'
        if r[2] == 'italic' and 'italic' not in b['f'].split()[3]: t = f'<i>{t}</i>'
        if r[3]:
            e = enlace(r[3]); e = '/work' if t == 'Work' and e == '/' else e; t = f'<a href="{esc(e)}"' + (' target="_blank" rel="noopener"' if e.startswith('http') else '') + f'>{t}</a>'
        o += t
    return o or '&nbsp;'

def fuente(b, op=1):
    m = re.match(r'(\S+) (\S+) (\S+) (\S+) (\S+) (rgba?\([^)]*\)) ?(\S*) ?(\S*)', b['f'])
    tam, lh, peso, sty, esp, col, al, cv = m.groups()
    rs = [r for r in b.get('runs', []) if len(r) > 5 and r[0].strip()]
    if rs and len({(r[5], r[1]) for r in rs}) == 1 and rs[0][5] != tam:  # el tamaño va en las letras, no en el párrafo
        tam, peso = rs[0][5], rs[0][1]; n = round(b['h'] / float(lh[:-2])) if b['h'] < 24 else 2; lh = f"{num(b['h'] / n)}px"
    if b.get('txt', '').startswith('Activa el sonido'): tam, lh, peso, esp, cv = '11px', '13.2px', '500', '-0.22px', 'cv'  # Elena: igual que los demás textos (en Framer va distinto)
    e = {'font-size': tam, 'line-height': lh}
    if peso != '500': e['font-weight'] = peso
    if sty != 'normal': e['font-style'] = sty
    if esp != 'normal': e['letter-spacing'] = esp
    e['color'] = color(col)
    if al in ('center', 'end', 'right'): e['text-align'] = al
    return e, bool(cv)

def bloque_texto(ns, padre, modo, clase='abs', etiqueta='p', posicion=True, efecto=''):
    """Un bloque de texto = uno o varios párrafos seguidos."""
    n = ns[0]; b = n.b[0]
    e, cv = fuente(b)
    if posicion:
        c = caja(n, padre, modo); del c['height']
        lh = float(re.match(r'[\d.]+', b['f'].split()[1]).group())
        # Si en el diseño ninguna línea se parte, aquí tampoco puede partirse
        enteras = all(h < lh * (x.b[0]['runs'].count(['BR']) + 1.5) for x in ns for h in x.rect('h'))
        if enteras:
            c['white-space'] = 'nowrap'
            if not re.search(r'\) (center|end|right)', b['f']): del c['width']
        e = {**c, **e}
    op = b.get('op', 1) / (padre.b[0].get('op', 1) if padre else 1)
    if 'op' in b and op < .985: e['opacity'] = num(op)
    ps = ''.join(f'<{etiqueta}{propio(x.b[0], b)}>{tramos(x.b[0])}</{etiqueta}>' for x in ns)
    cl = clase + (' cv' if cv else '') + (f' {efecto}' if efecto else '')
    return f'<div class="{cl}" style="{est(e)}">{ps}</div>'

def propio(b, base):
    """Estilo de un párrafo que no coincide con el primero de su bloque."""
    a, c = fuente(b)[0], fuente(base)[0]
    dif = {k: a.get(k, {'font-weight': '500', 'font-style': 'normal', 'letter-spacing': 'normal'}.get(k)) for k in {**a, **c} if a.get(k) != c.get(k)}
    if not b['txt'].strip(): dif = {k: v for k, v in dif.items() if k in ('font-size', 'line-height')}
    return f' style="{est(dif)}"' if dif else ''

def agrupar(nodos):
    """Junta los párrafos del mismo bloque."""
    out, bl = [], {}
    for n in nodos:
        if n['t'] == 'T':
            k = (n['blk'], id(n.p))
            if k in bl: bl[k].append(n); continue
            bl[k] = g = [n]; out.append(g)
        else: out.append(n)
    return out

def vacio(b): return color(b.get('bg', 'rgba(0,0,0,0)')) == 'transparent'

def pintar(nodo, hijos, padre, modo, clase='', pos=True):
    """Dibuja un nodo y lo que lleva dentro."""
    o = ''
    if isinstance(nodo, list): return bloque_texto(nodo, padre, modo)
    if nodo['t'] in ('IMG', 'VIDEO'): return media(nodo, padre, modo)
    c = caja(nodo, padre, modo); b = nodo.b[0]; clase += aparece(nodo)
    if not pos: c = {'height': c['height'], 'width': c['width']}
    if b.get('rad'): c['border-radius'] = b['rad']
    if not vacio(b): c['background'] = color(b['bg'])
    elif 'Fondo' in (b.get('nm') or '') and b.get('bi'):
        c['background'] = color(re.search(r'fill=%22(rgba?\([^)]*\))', b['bi']).group(1)); c['border-radius'] = '1px'
    if b.get('ov') == 'clip' or b['t'] == 'C': c['overflow'] = 'hidden'
    if b.get('bd'): c['border-bottom'] = '.6px solid rgb(207,207,207)'  # el navegador lo ajusta: medio píxel en pantallas de alta resolución
    op = b.get('op', 1) / (padre.b[0].get('op', 1) if padre else 1)
    if op < .985: c['opacity'] = num(op)
    for h in agrupar(hijos.get(id(nodo), [])): o += pintar(h, hijos, nodo, modo)
    return f'<div class="{("abs " if pos else "") + clase.strip()}" style="{est(c)}">{o}</div>'

def arbol(nodos):
    h = {}
    for n in nodos: h.setdefault(id(n.p), []).append(n)
    return h

# ---------- cabeceras ----------
MENU = [('Work', '/work'), ('About', '/about'), ('Moodboard', '/moodboard')]
def cabecera(pag, clase):
    nom = '<span class="c-nombre">Elena del Campo</span>' if pag == '_' else '<a class="c-nombre" href="/">Elena del Campo</a>'
    act = {'_work': 'Work', '_about': 'About', '_moodboard': 'Moodboard'}.get(pag)
    li = ''.join(f'<a class="{"izq" if t == "Work" else "der"} c-{t.lower()}" href="{u}"{" aria-current=page" if t == act else ""}>{t}</a>' for t, u in MENU)
    return (f'<header class="cab {clase}">{nom}'
            f'<span class="c-prof">Art Director &amp; Graphic Designer</span><nav>{li}</nav></header>')

def es_cab(n):
    return n['t'] == 'T' and n['y'] == 16 or n['t'] == 'B' and (n['nm'] or '').startswith(('Menú', 'Cabecera (solo'))

def vista(modo, H, cuerpo, clase=''):
    return f'<div class="v v-{modo} {clase}" style="height:{expr(H, modo)}">{cuerpo}</div>'

# ---------- páginas de proyecto ----------
def proyecto(pag, slug):
    global MODO
    out = {}
    for modo in ANCHOS:
        MODO = modo
        nodos, H = leer(pag, modo)
        nodos = [n for n in nodos if not es_cab(n)]
        fijos = [n for n in nodos if n['pos']]; libres = [n for n in nodos if not n['pos']]
        hj = arbol(nodos); tope = lambda n: n.p is None or es_cab(n.p) or n.p not in nodos
        # panel fijo de la izquierda (o cabecera fija en el móvil)
        panel = ''
        alto = BASE[modo] and (844 if modo == 'm' else 800)
        base_f = [n for n in fijos if tope(n)]
        if modo == 'm':
            cab = [n for n in base_f if (n['nm'] or '').startswith('Cabecera proyecto')]
            base_f = [x for c in cab for x in hj.get(id(c), []) if not es_cab(x)] + [n for n in base_f if n not in cab]
        for g in agrupar(base_f):
            n = g[0] if isinstance(g, list) else g
            y = n.rect('y')
            href = enlace(n.b[0].get('href')) if n.b[0].get('href') else None
            if n['nm'] == 'Fondo botón':
                panel += f'<a class="sig-m" style="left:{expr(n.rect("x"), modo)};top:{num(n["y"])}px" href="{href}">Siguiente &gt;</a>'; continue
            if isinstance(g, list) and n.b[0]['txt'].startswith('Siguiente >') and modo == 'm': continue
            if isinstance(g, list):
                t = n.b[0]['txt']
                etq = 'h1' if n.b[0]['f'].startswith(('18px', '19px')) and '600' in n.b[0]['f'] else 'p'
                ef = 'lineas' if n.b[0]['cn'].startswith(('Descrip', 'Crédit', 'Proyecto desa')) or 'proyecto:' in t or t.startswith('Proyecto desa') else ''
                if modo == 'm': ef = ''  # en el móvil los textos de proyecto no llevan animación
                s = bloque_texto(g, None, modo, 'abs', etq, True, ef)
                # En tablet una línea de Thermomix cabe por décimas; en el diseño «en» baja a la siguiente
                if slug == 'algo-se-cuece' and modo == 't' and 'inspiran en' in ''.join(x.b[0]['txt'] for x in g): s = re.sub(r'width:([\d.]+)px', lambda m: f'width:{num(float(m[1]) - 1.5)}px', s, count=1)
            else:
                if href:
                    txt = hj[id(n)][0].b[0]['txt']
                    s = f'<a class="abs boton" style="left:{expr(n.rect("x"), modo)};top:{num(y[0])}px" href="{href}"><span>{esc(txt)}</span></a>'
                else: s = pintar(g, hj, None, modo)
            if y[0] > 600 and modo != 'm':  # anclado al pie de la pantalla
                h = sum(q['h'] for q in (g if isinstance(g, list) else [g]))
                s = re.sub(r'top:[^;"]+', f'bottom:{num(alto - y[0] - h)}px', s, count=1)
            panel += s
        # galería
        raiz = [n for n in libres if tope(n)]
        FALTAN[:] = APAR[slug][modo]
        if modo == 'm': gal = flujo(raiz, hj, H)
        else:
            gal = ''.join(pieza(g, hj) for g in agrupar(raiz))
        if FALTAN: print('sin colocar', slug, modo, FALTAN)
        out[modo] = (f'<div class="fijo">{panel}</div>', gal, H)
    if out['d'][0] == out['x'][0]: pass
    v = ''
    for modo in ANCHOS:
        p, g, H = out[modo]
        if modo == 'm': v += f'<div class="v v-m"><div class="titulo-m">{p}</div>{g}</div>'
        else: v += vista(modo, H, p + g)
    return cabecera(pag, 'cab-dif') + f'<main>{v}</main>'

# Flecha de los enlaces de Contacto en móvil y tablet (la pidió Elena; dibujada para que el iPhone no la cambie por un emoji)
FLECHA = '<svg class="flecha" viewBox="0 0 8 8" width="8" height="8" aria-hidden="true"><path d="M1 7 6.9 1.1M2.2 1.1h4.7v4.7" fill="none" stroke="currentColor" stroke-width="1.05"/></svg>'
APAR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'medidas', 'apariciones.json')))
FALTAN = []
def aparece(n):
    """« aparece» si esa pieza lleva el efecto de aparición en el diseño (cambia según el formato)."""
    c = [q for q in FALTAN if all(abs(q[i] - n[k]) < 2.5 for i, k in enumerate('xywh') if k != 'y') and abs(q[1] - n['y']) < 50]
    if c: FALTAN.remove(min(c, key=lambda q: abs(q[1] - n['y']))); return ' aparece'
    return ''

def pieza(g, hj):
    return pintar(g, hj, None, MODO)

def flujo(raiz, hj, H):
    """Móvil: las piezas van en columna, porque el alto de los textos cambia con el ancho."""
    # Elena pidió (31 dic 2026) la misma entrada de textos y piezas que en tablet; en Framer el móvil no la tiene
    gr = agrupar(raiz); it = []
    for g in gr:
        ns = g if isinstance(g, list) else [g]
        it.append((ns[0]['y'], ns[-1]['y'] + ns[-1]['h'], g))
    it.sort(key=lambda q: q[0])
    bandas = []
    for y0, y1, g in it:
        if bandas and y0 < bandas[-1][1] - 1 and not isinstance(g, list): bandas[-1][2].append(g); bandas[-1][1] = max(bandas[-1][1], y1)
        else: bandas.append([y0, y1, [g]])
    o, ant, aviso = '', 0, ''
    # Modular Series: Elena quiere el aviso del sonido al final del primer bloque de texto, no encima de la primera pieza
    if isinstance(bandas[0][2][0], list) and bandas[0][2][0][0].b[0]['txt'].startswith('Activa el sonido'):
        y0, _, (g,) = bandas.pop(0); aviso = f'<p><br></p><p>{tramos(g[0].b[1])}</p>'; ant = bandas[0][0] - y0; H = [h - 3 for h in H]
    arriba = lambda gs: [min(v) for v in zip(*((g[0] if isinstance(g, list) else g).rect('y') for g in gs))]
    for i, (y0, y1, gs) in enumerate(bandas):
        m = num(y0 - ant); ant = y1
        if isinstance(gs[0], list):
            e, cv = fuente(gs[0][0].b[0])
            if gs[0][0].b[0].get('op', 1) < .985: e['opacity'] = num(gs[0][0].b[0]['op'])
            # Hay textos con alto fijo: lo que va debajo no sube aunque ocupen menos líneas
            hs = [b - a + h for a, b, h in zip(gs[0][0].rect('y'), gs[0][-1].rect('y'), gs[0][-1].rect('h'))]
            if i + 1 < len(bandas) and max(hs) - min(hs) > 1:
                sig = [b - a for a, b in zip(arriba(gs), arriba(bandas[i + 1][2]))]
                if max(sig) - min(sig) < 1: e['min-height'] = f'{num(y1 - y0)}px'
            ps = ''.join(f'<p{propio(x.b[1], gs[0][0].b[1])}>{tramos(x.b[1])}</p>' for x in gs[0])
            ps += aviso; aviso = ''
            o += f'<div class="texto-m{" cv" if cv else ""} lineas" style="margin-top:{m}px;{est(e)}">{ps}</div>'
        else:
            dentro = ''
            for g in gs:
                s = pieza(g, hj)
                s = re.sub(r'top:[^;"]+', f'top:{num(g["y"] - y0)}px', s, count=1); dentro += s
            o += f'<div class="banda aparece" style="margin-top:{m}px;height:{num(y1 - y0)}px">{dentro}</div>'
    return f'<div class="flujo" style="min-height:{num(H[1])}px">{o}</div>'

# ---------- Home ----------
NP = {'Modular Series': 'modular-series', 'Inditex Audiovisual': 'inditex-audiovisual', 'Inditex Social': 'inditex-social', 'Thermomix': 'algo-se-cuece',
      'Kaiku': 'kaiku', 'Beata Pasta': 'beata-pasta', 'Bocaminas': 'bocaminas', 'Tintoretto': 'tintoretto', 'Barcelona': 'barcelona'}
def home(pag):
    global MODO
    v = ''
    par = {'m': (390, 600), 't': (810, 1100), 'd': (1200, 1400), 'x': (1440, 1920)}
    for modo in ANCHOS:
        MODO = modo; nodos, H = leer(pag, modo); hj = arbol(nodos); o = ''
        for g in agrupar([n for n in nodos if n.p is None]):
            n = g[0] if isinstance(g, list) else g
            if es_cab(n): continue
            nm = n['nm'] or ''
            if nm.startswith('Fila proyecto'):
                s = pintar(n, hj, None, modo, 'fila'); slug = NP[nm.split('· ')[1]]
                s = '<a href="/projects/' + slug + '" data-p="' + slug + '"' + s[4:-6] + '</a>'
                o += s
            elif nm == 'Intro':
                o += re.sub(r'<video ', '<video autoplay ', pintar(n, hj, None, modo, 'intro')).replace(' data-src=', ' data-ya data-src=')
            else: o += pintar(g, hj, None, modo) if n['txt'] is None or n['y'] < 1000 else pie(g, modo, H)
        w = par[modo]
        for nombre, slug in NP.items():
            a, b = (PREV[f'{q}|{nombre}'][0] for q in w)
            # a, b: imagen; el último marco es el recuadro que la recorta
            (ax, ay, aw, ah), (bx, *_) = a['z'][-1][6:10], b['z'][-1][6:10]
            iz = expr2(ax, bx, w)
            f = ARCH[a['src']]
            fondo = ';background:#000' if slug in ('inditex-social', 'tintoretto') else ''
            o += (f'<a class="previa" data-p="{slug}" href="/projects/{slug}" tabindex="-1" aria-hidden="true" style="left:{iz};top:{num(ay)}px;width:{num(aw)}px;height:{num(ah)}px{fondo}">'
                  f'<img class="abs" data-src="/media/{f["f"]}" alt="" style="left:{num(a["x"] - ax)}px;top:{num(a["y"] - ay)}px;width:{num(a["w"])}px;height:{num(a["h"])}px"></a>')
        v += vista(modo, H, o)
    return cabecera(pag, 'cab-blanca') + f'<main>{v}</main>'

def expr2(a, b, w):
    k = (b - a) / (w[1] - w[0]); c = a - k * w[0]
    return f'calc({num(k * 100)}cqw {"+" if c >= 0 else "-"} {num(abs(c))}px)' if k else num(a) + 'px'

def pie(g, modo, H):
    """Menú del pie: en pantallas muy altas baja hasta el borde inferior (salvo en el móvil)."""
    t = bloque_texto(g, None, modo, 'abs pie' + (' der' if g[0]['txt'] in ('About', 'Moodboard') else ''))
    if modo == 'm': return t
    n = g[0]; ab = expr([h - y - q for h, y, q in zip(H, n.rect('y'), n.rect('h'))], modo)
    return re.sub(r'top:[^;"]+', f'bottom:{ab}', t, count=1)

# ---------- Work ----------
def work(pag):
    global MODO
    v = ''
    for modo in ANCHOS:
        MODO = modo; nodos, H = leer(pag, modo); hj = arbol(nodos); o = ''; tar = {}
        for n in [n for n in nodos if n.p is None]:
            if es_cab(n): continue
            if n['href']: tar.setdefault(enlace(n['href']), []).append(n)
            else: o += pie([n], modo, H) if n['t'] == 'T' else pintar(n, hj, None, modo)
        for h, ns in tar.items():
            caja0 = Nodo([{'x': min(n.b[i]['x'] for n in ns), 'y': min(n.b[i]['y'] for n in ns),
                           'w': max(n.b[i]['x'] + n.b[i]['w'] for n in ns) - min(n.b[i]['x'] for n in ns),
                           'h': max(n.b[i]['y'] + n.b[i]['h'] for n in ns) - min(n.b[i]['y'] for n in ns)} for i in range(len(ANCHOS[modo]))])
            o += f'<a class="abs tarjeta" href="{h}" style="{est(caja(caja0, None, modo) | pos0(caja0, modo))}">' + ''.join(marco(g, pintar(g, hj, caja0, modo), hj) for g in agrupar(sueltos(ns, hj))) + '</a>'
        v += vista(modo, H, o)
    return cabecera(pag, 'cab-gris') + f'<main>{v}</main>'

def sueltos(ns, hj):
    """Una tarjeta que viene entera en una caja se reparte en marco y textos, como las demás."""
    return hj.get(id(ns[0]), []) if len(ns) == 1 and ns[0]['t'] == 'B' else ns

def marco(g, s, hj):
    """Marca la imagen de la tarjeta, que es lo que encoge al pasar el ratón."""
    if isinstance(g, list) or not ('<video' in s or '<img' in s): return s
    return s.replace('class="abs ', 'class="abs marco ', 1) if 'class="abs ' in s.split('>')[0] else s.replace('class="abs"', 'class="abs marco"', 1)

def pos0(n, modo): return {'left': expr(n.rect('x'), modo), 'top': expr(n.rect('y'), modo)}

# ---------- Moodboard ----------
def radio(b, modo):
    r = b.get('rad', '0')
    return r if modo == 'm' or not re.fullmatch(r'[\d.]+px', r) else f'{num(float(r[:-2]) / 12)}cqw'

def ajuste(b):
    """Encaje de la imagen cuando no es el normal (llenar la caja, centrada)."""
    return (f';object-fit:{b["fit"]}' if b['fit'] != 'cover' else '') + (f';object-position:{b["op2"]}' if b['op2'] != '50% 50%' else '')
def moodboard(pag):
    global MODO
    v = ''
    for modo in ANCHOS:
        MODO = modo; nodos, H = leer(pag, modo); o = ''; ult = None
        for g in agrupar([n for n in nodos if not es_cab(n) and not (n.p and es_cab(n.p))]):
            n = g[0] if isinstance(g, list) else g
            if n['t'] == 'IMG':
                if ult: o += ult + '</figure>'
                f = ARCH[n['src']]; c = caja(n, None, modo) | pos0(n, modo)
                tit = TITULOS.get(n['src'].split('.')[0]); dat = ''
                if modo == 'm' and tit: dat = f' data-t="{esc(tit[0])}" data-b="{tit[1]}" data-i="{tit[2]}"'
                alt = esc(tit[0]) if tit else ''
                ult = f'<figure class="abs pieza" style="{est(c)}"{dat}><img src="/media/{f["f"]}" width="{f["w"]}" height="{f["h"]}" loading="lazy" decoding="async" alt="{alt}" style="border-radius:{radio(n.b[0], modo)}{ajuste(n.b[0])}">'
            elif n['t'] == 'T' and n['cn'] == 'Pie de foto' and ult:
                ult += f'<figcaption>{tramos(n.b[0])}</figcaption>'
            elif isinstance(g, list) and any(q[3] for q in n.b[0]['runs'] if len(q) > 3):  # menú de abajo
                o += bloque_texto(g, None, modo, 'abs pie' + (' der' if n['txt'] in ('About', 'Moodboard') else ''))
            else: o += pintar(g, arbol(nodos), None, modo)
        o += ult + '</figure>' if ult else ''
        v += vista(modo, H, o)
    return cabecera(pag, 'cab-gris') + f'<main>{v}</main>'

# ---------- About ----------
def about(pag):
    global MODO
    v = ''
    for modo in ANCHOS:
        MODO = modo; nodos, H = leer(pag, modo); hj = arbol(nodos); o = ''
        nodos = [n for n in nodos if not es_cab(n) and not (n.p and es_cab(n.p))]
        bio = [n for n in nodos if n['t'] == 'T' and n['cn'].startswith('Bio')]
        exp = next(n for n in nodos if n['cn'] == 'Texto Experiencia')['y']
        ult = bio[-1]; centro = (bio[0].b[0]['y'] + ult.b[0]['y'] + ult.b[0]['h']) / 2
        c0 = expr(bio[0].rect('w'), modo) if modo != 'x' else 'min(' + expr([bio[0].b[0]['w'], bio[0].b[0]['w'] * 1904 / 1424 + 0, 0][:1] + [bio[0].b[0]['w'] * 1920 / 1440] * 2, modo) + ',585px)'
        if modo == 'x': c0 = 'min(calc(40cqw - 6.4px),584.5px)'
        e, _ = fuente(bio[0].b[0])
        ps = ''.join(f'<p>{tramos(x.b[0])}</p>' for x in bio)
        o += (f'<section class="bio" style="top:{num(centro)}px;width:{c0}"><div class="etiqueta">{"<span>Sobre mí</span>"}</div>'
              f'<div class="cv {"lineas movil" if modo == "m" else "lineas lento"}" style="{est(e)}">{ps}</div></section>')
        ns = 0
        for g in agrupar([n for n in nodos if n.p is None or n.p not in nodos]):
            n = g[0] if isinstance(g, list) else g
            if n in bio or n['cn'] in ('Marco título', 'Título Sobre mí'): continue
            nm = n['nm'] or ''
            if nm.startswith('Etiqueta'):
                y = exp if nm.endswith('Experiencia') else n['y']
                o += f'<div class="abs etiqueta" style="left:{expr(n.rect("x"), modo)};top:{num(y)}px"><span>{esc(hj[id(n)][0].b[0]["txt"])}</span></div>'
            elif nm in ('Grande', 'Pequeño'):
                t = hj[id(n)][0].b[0]; e, _ = fuente(t); txt = t['txt']; s = est({**pos0(n, modo), **e, 'animation-delay': f'{(.8 + .07 * ns if ns < 5 else .87 + .07 * (ns - 5)):.2f}s'}); ns += 1
                if txt in SERVICIOS: o += f'<div class="abs cv corchetes sube" style="{s}"' + f' data-cursor="{esc(SERVICIOS[txt])}"' + f'><span>{esc(txt)}</span></div>'
                else:
                    h = n['href']; o += f'<a class="abs cv corchetes sube" style="{s}" href="{esc(h)}"{" target=_blank rel=noopener" if h.startswith("http") else ""}><span>{esc(txt)}</span>{FLECHA if modo in "mt" else ""}</a>'
            elif isinstance(g, list): o += bloque_texto(g, None, modo, 'abs', 'p', True, 'lineas' + (' tarde' if n['cn'] == 'Texto Formación' else ' algo'))
            else: o += pintar(g, hj, None, modo)
        y0, y1 = {'m': (765, 1751), 't': (768, 1287), 'd': (789, 1365), 'x': (919, 1495)}[modo]
        o = f'<div class="abs zona" style="left:0;right:0;top:{y0}px;height:{y1 - y0}px"></div>' + o
        v += vista(modo, H, o)
    return cabecera(pag, 'cab-gris') + f'<main>{v}</main>'

# ---------- salida ----------
# Cloudflare Web Analytics: código (público) del sitio; vacío = no se miden visitas
ANALITICA = '624d5e1146ba4eadaf9736d8b2678d4a'
MEDIDOR = f'''<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{ANALITICA}"}}'></script>\n''' if ANALITICA else ''

def pagina(ruta, cuerpo, clase):
    doc = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>{esc(TITULO)}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(TITULO)}">
<meta property="og:image" content="https://elenadeel.github.io/compartir-estampas.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icono-claro.png" media="(prefers-color-scheme: light)">
<link rel="icon" href="/icono-oscuro.png" media="(prefers-color-scheme: dark)">
<link rel="preload" href="/fuentes/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/estilos.css">
<script src="/web.js" defer></script>
</head>
<body class="{clase}">
{cuerpo}
{MEDIDOR}</body>
</html>
'''
    d = os.path.join(SAL, ruta); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, 'w').write(doc)

if __name__ == '__main__':
    pagina('index.html', home('_'), 'p-home')
    pagina('work.html', work('_work'), 'p-work')
    pagina('about.html', about('_about'), 'p-about')
    pagina('moodboard.html', moodboard('_moodboard'), 'p-moodboard')
    for slug, _ in PROY: pagina(f'projects/{slug}.html', proyecto(f'_projects_{slug}', slug), 'p-proyecto')
    print('hecho')
