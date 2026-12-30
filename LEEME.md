# Elenadeel

Portfolio de Elena del Campo. Web estática, sin dependencias.

- `docs/`: la web tal y como se publica (13 páginas, `estilos.css`, `web.js`, fotos, vídeos y tipografía Inter).
- `construir/construir.py`: genera las páginas de `docs/` a partir de `construir/medidas/` (posición de cada pieza en cada tamaño de pantalla).
- `construir/medir.py`: vuelve a medir el diseño publicado cuando cambia.

Para regenerar las páginas: `python3 construir/construir.py`

Publicación: GitHub Pages, rama `main`, carpeta `/docs`, dirección https://elenadeel.github.io
