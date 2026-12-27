# mcarbonell.github.io

Sitio personal y blog de investigación de Mario Raúl Carbonell Martínez (**Lab Notebook**). Estático, modo claro por defecto con cambio a modo oscuro, soporte KaTeX, RSS (`feed.xml`) y cero dependencias externas (solo Python 3 stdlib).

## Estructura

- `posts/YYYY-MM-DD-slug.md` — Artículos en Markdown (fuente del blog).
- `data/research.json` — Listado de líneas de investigación y repositorios mostrados en `02/research`.
- `build.py` — Generador estático en Python puro.
- `styles.css` y `theme.js` — Diseño **Lab Notebook**, modo claro/oscuro y filtros por etiqueta/categoría.
- Generados por `build.py`:
  - `index.html` (`01/blog`, portada)
  - `blog/<slug>/index.html` (cada artículo)
  - `research/index.html` (`02/research`)
  - `about/index.html` (`03/about`)
  - `feed.xml` (RSS 2.0)

## Publicar un nuevo artículo

1. Crea un archivo en `posts/`, por ejemplo `posts/2026-12-29-mi-articulo.md`:

```markdown
---
title: Título del artículo en inglés
date: 2026-12-29
tags: [architectures, optimisation]
summary: Resumen breve de una o dos líneas para el listado y OpenGraph.
math: true
---

Contenido en **Markdown** con soporte para `$O(N)$`, bloques `$$...$$`, código y tablas.
```

> Si añades `draft: true` en el frontmatter, `build.py` lo ignorará hasta que lo quites.

2. Genera el sitio:

```powershell
python build.py
```

3. Revisa en local abriendo `index.html` en tu navegador y publica:

```powershell
git add .
git commit -m "post: título corto"
git push
```

## Reglas editoriales

- Mantener el contenido público en **inglés**.
- Verificar cualquier cifra nueva contra el README o logs del repositorio correspondiente antes de publicar.
- Documentar los criterios de falsación y publicar también resultados negativos cuando una hipótesis se descarte.
