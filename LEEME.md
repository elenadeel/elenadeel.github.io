# Elenadeel

Portfolio de Elena del Campo. Web estática, sin dependencias.

- `publica/`: la web tal y como se publica (13 páginas, `estilos.css`, `web.js`, fotos, vídeos y tipografía Inter).
- `construir/construir.py`: genera las páginas de `publica/` a partir de `construir/medidas/` (posición de cada pieza en cada tamaño de pantalla).
- `construir/medir.py`: vuelve a medir el diseño publicado cuando cambia.

Para regenerar las páginas: `python3 construir/construir.py`

Publicación en Cloudflare Pages: sin comando de construcción, carpeta de salida `publica`.
