// Elenadeel: comportamiento de la web
(() => {
  const d = document, raiz = d.documentElement, $ = (s, e = d) => [...e.querySelectorAll(s)]
  raiz.classList.add('js')
  const visible = (e) => e.offsetParent !== null || e.getClientRects().length > 0
  const ver = (els, fn, op) => { const o = new IntersectionObserver((xs) => xs.forEach((x) => { if (x.isIntersecting) { o.unobserve(x.target); fn(x.target) } }), op); els.forEach((e) => o.observe(e)) }

  // Vídeos: se cargan al acercarse y solo se reproducen a la vista
  const vid = new IntersectionObserver((xs) => xs.forEach(({ target: v, isIntersecting: si }) => {
    if (si) { if (!v.src) { v.src = v.dataset.src; v.preload = 'auto' } if (!v.dataset.parado) v.play().catch(() => {}) }
    else if (v.src) v.pause()
  }), { rootMargin: '1000px' })
  $('video').forEach((v) => {
    vid.observe(v)
    if (v.controls) v.addEventListener('pointerdown', () => setTimeout(() => { v.dataset.parado = v.paused ? 1 : '' }, 300))
  })

  // Las piezas de los proyectos aparecen al llegar a ellas
  ver($('.aparece'), (e) => e.classList.add('ya'), { threshold: 0.15 })
  ver($('.sube'), (e) => e.classList.add('ya'))

  // Las etiquetas de About flotan solo cuando se ven, cada una a su ritmo
  const flota = new IntersectionObserver((xs) => xs.forEach((x) => x.target.classList.toggle('a-la-vista', x.isIntersecting)))
  $('.etiqueta').forEach((e) => flota.observe(e))

  // Los textos entran línea a línea
  const enLineas = (bloque) => {
    const lento = bloque.classList.contains('lento'), algo = bloque.classList.contains('algo'), tarde = bloque.classList.contains('tarde'), movil = bloque.classList.contains('movil')
    let t = algo ? 0.1 : tarde ? 0.8 : 0
    const original = bloque.innerHTML, dur = lento ? 2 : algo || tarde || movil ? 1 : 1.2, paso = movil ? 0.022 : 0.07
    $('p', bloque).forEach((p) => {
      if (!p.textContent.trim()) return
      const w = d.createTreeWalker(p, NodeFilter.SHOW_TEXT), nodos = []
      while (w.nextNode()) nodos.push(w.currentNode)
      nodos.forEach((n) => { n.data.split(/(?<= )/).forEach((txt) => { const s = d.createElement('span'); s.dataset.w = ''; s.textContent = txt; n.before(s) }); n.remove() })
      // Conserva negritas y demás estilos de cada palabra
      const conEstilo = (s) => { let h = s.innerHTML, q = s.parentElement; while (q !== p) { const c = q.cloneNode(false); c.innerHTML = h; h = c.outerHTML; q = q.parentElement } return h }
      const filas = [[]]; let y = null
      $('[data-w],br', p).forEach((s) => {
        if (s.localName === 'br') { filas.push([]); y = null; return }
        const b = s.getBoundingClientRect().bottom
        if (y !== null && b - y > 6) filas.push([])
        y = b; filas.at(-1).push(conEstilo(s))
      })
      p.innerHTML = filas.map((f) => `<span class="linea" style="--d:${dur}s;animation-delay:${(t += paso).toFixed(3)}s">${f.join('') || '&nbsp;'}</span>`).join('')
    })
    bloque.classList.add('ya')
    setTimeout(() => { bloque.innerHTML = original }, (t + dur) * 1000 + 100)
  }
  d.fonts.ready.then(() => ver($('.lineas'), enLineas))

  // Con el dedo, los enlaces enseñan al tocarlos lo mismo que con el ratón encima (corchetes, opacidad, encogido) y después se abren
  let puntero = 'mouse', viaje
  const sinToque = () => $('.toque').forEach((e) => e.classList.remove('toque'))
  addEventListener('pointerdown', (e) => { puntero = e.pointerType }, { capture: true, passive: true })
  addEventListener('pageshow', sinToque)
  d.addEventListener('click', (e) => {
    const a = e.target.closest('.cab a,.pie a,.intro a,a.corchetes,.boton,.tarjeta')
    if (!a || !a.href || puntero === 'mouse' || !e.detail) return
    sinToque(); clearTimeout(viaje); a.classList.add('toque')
    const fuera = a.target || a.origin !== location.origin || a.getAttribute('href') === '#' || a.hasAttribute('aria-current')
    if (!fuera) e.preventDefault()
    viaje = setTimeout(() => { if (fuera) sinToque(); else location.href = a.href }, fuera ? 700 : 350)
  })

  // El enlace a la página en la que ya estás sube al principio con un desplazamiento suave
  d.addEventListener('click', (e) => {
    const a = e.target.closest('a')
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || !(a.getAttribute('href') === '#' || a.hasAttribute('aria-current'))) return
    e.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' })
  })

  // Home: vista previa de cada proyecto
  const filas = $('.fila')
  if (filas.length) {
    const ancho = matchMedia('(min-width:1200px)')
    const mia = (f) => $('.previa', f.closest('.v')).find((p) => p.dataset.p === f.dataset.p)
    const hay = () => $('.previa.si').length > 0 // con una vista abierta, tocar en otra parte solo la cierra
    const quitar = () => $('.previa.si,.fila.si').forEach((e) => e.classList.remove('si'))
    const poner = (f) => { quitar(); const p = mia(f), i = p.firstElementChild; if (!i.src) i.src = i.dataset.src; p.classList.add('si'); f.classList.add('si') }
    filas.forEach((f) => {
      f.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && ancho.matches) poner(f) })
      f.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && ancho.matches && !e.relatedTarget?.closest?.('.previa.si')) quitar() })
      f.addEventListener('click', (e) => { if (!ancho.matches) { e.preventDefault(); if (hay()) quitar(); else poner(f) } })
    })
    // La vista previa sigue abierta mientras el ratón está encima de ella
    $('.previa').forEach((p) => p.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && ancho.matches) { const f = e.relatedTarget?.closest?.('.fila'); if (!f || mia(f) !== p) quitar() } }))
    $('main')[0].addEventListener('click', (e) => { if (!e.target.closest('.fila,.previa')) quitar() })
    addEventListener('load', () => $('.previa img').filter((i) => getComputedStyle(i.closest('.v')).display !== 'none').forEach((i) => { i.src = i.dataset.src }))
    addEventListener('pageshow', quitar)
  }

  // About: al tocar un servicio sale su descripción debajo y los siguientes le hacen sitio
  const servicios = $('.corchetes[data-cursor]')
  if (servicios.length) {
    let nota, abierto
    const cerrar = () => { nota?.remove(); abierto?.classList.remove('toque'); nota = abierto = null; $('.corre').forEach((e) => { e.style.translate = '' }) }
    servicios.forEach((s) => s.addEventListener('click', () => {
      if (puntero === 'mouse' && innerWidth >= 1200) return
      const era = abierto; cerrar()
      if (s === era) return
      abierto = s; s.classList.add('toque')
      const v = s.closest('.v'), x = s.offsetLeft, y = s.offsetTop + s.offsetHeight + 4
      nota = d.createElement('div'); nota.className = 'nota'; nota.role = 'status'; nota.textContent = s.dataset.cursor
      Object.assign(nota.style, { left: x + 'px', top: y + 'px', width: Math.min(240, v.clientWidth - x - 16) + 'px' })
      v.append(nota)
      const lista = servicios.filter((q) => v.contains(q)), fin = lista.at(-1), baja = nota.offsetHeight + 4
      const arriba = (e) => { let t = 0; for (; e && e !== v; e = e.offsetParent) t += e.offsetTop; return t }
      const contacto = $('.etiqueta,a.corchetes', v).filter((e) => arriba(e) > arriba(fin))
      const falta = Math.max(0, arriba(fin) + fin.offsetHeight + baja + 24 - Math.min(...contacto.map(arriba)))
      const mover = (e, px) => { e.classList.add('corre'); e.style.translate = `0 ${px}px` }
      lista.slice(lista.indexOf(s) + 1).forEach((e) => mover(e, baja))
      if (falta) contacto.forEach((e) => mover(e, falta))
    }))
    d.addEventListener('pointerup', (e) => { if (!e.target.closest?.('.corchetes[data-cursor]')) cerrar() })
    addEventListener('resize', () => { if (abierto && !abierto.offsetParent) cerrar() })
  }

  // Moodboard en el móvil: al tocar un objeto sale su título
  const mm = $('.p-moodboard .v-m')[0]
  if (mm) {
    let rot, act, reloj
    const piezas = $('.pieza', mm)
    const cerrar = () => { rot?.remove(); rot = act = null; clearTimeout(reloj); piezas.forEach((p) => { p.style.translate = '' }) }
    mm.addEventListener('click', (e) => {
      const p = e.target.closest('.pieza'), era = act
      cerrar()
      if (!p || p === era || !p.dataset.t) return
      act = p
      const x = p.offsetLeft, y = p.offsetTop, w = p.offsetWidth, m = w * p.dataset.i
      rot = d.createElement('div'); rot.className = 'rotulo'; rot.role = 'status'; rot.textContent = p.dataset.t
      const top = y + p.offsetHeight * (1 - p.dataset.b) + 10
      Object.assign(rot.style, { left: x + m + 'px', top: top + 'px', width: w + 6 - m + 'px' })
      mm.append(rot)
      const debajo = piezas.filter((q) => Math.abs(q.offsetLeft - x) < 20 && q.offsetTop > y)
      const baja = Math.max(0, top + rot.offsetHeight + 8 - Math.min(...debajo.map((q) => q.offsetTop), 1e9))
      if (debajo.length) debajo.forEach((q) => { q.style.translate = `0 ${baja}px` })
      reloj = setTimeout(cerrar, 3000)
    })
  }

  // Proyectos: la cabecera es gris y pasa a blanco (en diferencia) sobre las imágenes
  const cab = $('.cab-dif')[0]
  if (cab) {
    const hayImagen = (x, y) => {
      for (const e of d.elementsFromPoint(x, y)) {
        if (e === raiz || e === d.body) break
        if (cab.contains(e) || e.id === 'cursor') continue
        if (e.matches('img,video')) return true
        const f = getComputedStyle(e).backgroundColor.match(/[\d.]+/g)
        if (!f) continue
        const [r, g, b, a = 1] = f.map(Number)
        if (a < 0.5) continue
        return Math.min(r, g, b) < 235
      }
      return false
    }
    let ped = 0
    const medir = () => { ped = 0; $('a,span', cab).forEach((t) => {
      const rg = d.createRange(); rg.selectNodeContents(t); const c = rg.getBoundingClientRect(); if (!c.width) return
      t.toggleAttribute('data-sobre', [0.1, 0.5, 0.9].some((p) => hayImagen(c.left + c.width * p, c.top + c.height / 2)))
    }) }
    const pedir = () => { ped ||= requestAnimationFrame(medir) }
    medir(); [300, 1000, 2500].forEach((ms) => setTimeout(pedir, ms))
    addEventListener('scroll', pedir, { passive: true }); addEventListener('resize', pedir)
  }

  // Cursor: cuadrado gris; "Scroll" en la entrada de la Home y en "Sobre mí"; en About, las descripciones de los servicios
  if (matchMedia('(hover:hover) and (pointer:fine)').matches) {
    const c = d.createElement('div'); c.id = 'cursor'; d.body.append(c)
    const about = d.body.classList.contains('p-about'); let antes
    addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return
      const ok = true; raiz.classList.toggle('con-cursor', ok); c.classList.toggle('si', ok); if (!ok) return
      c.style.transform = `translate(${e.clientX}px,${e.clientY}px)`
      const s = innerWidth >= 1200 && e.target.closest?.('[data-cursor]'), en = (q) => e.target.closest?.(q)
      const zona = about && $('.zona').find(visible)?.getBoundingClientRect()
      const scroll = about ? !(e.clientY >= zona.top && e.clientY < zona.bottom) && !(en('a') && innerWidth >= 1200) : en('.intro,.cab') && !en('a') && e.pageY >= 29.2
      const k = s ? s.dataset.cursor : scroll ? '#' : ''
      if (k === antes) return
      antes = k; c.classList.toggle('scroll', k === '#'); c.classList.toggle('claro', k === '#' && !about); c.innerHTML = ''
      if (k === '#') c.textContent = 'Scroll'
      else if (k) { const t = d.createElement('div'); t.textContent = k; c.append(t) }
    }, { passive: true })
    raiz.addEventListener('pointerleave', () => c.classList.remove('si'))
  }
})()
