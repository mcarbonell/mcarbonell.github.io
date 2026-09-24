# mcarbonell.github.io

Sitio personal estático (portfolio para candidaturas AISI/DeepMind). Sin build, sin dependencias: solo `index.html` + `styles.css`.

## Publicar (una sola vez)

1. Crear un repo **público** en GitHub con el nombre exacto: **`mcarbonell.github.io`** (https://github.com/new).
2. Desde esta carpeta:

```bash
git init
git add .
git commit -m "Personal portfolio site"
git branch -M main
git remote add origin https://github.com/mcarbonell/mcarbonell.github.io.git
git push -u origin main
```

3. GitHub Pages se activa solo para los repos de usuario; si no,: **Settings → Pages → Source: Deploy from branch → `main` / `(root)`**.
4. El sitio quedará en **https://mcarbonell.github.io/** — esa URL es la que poner en el campo *Personal Webpage* de las candidaturas de AISI.

## Editar contenido

Todo el contenido está en `index.html` (texto en inglés). Tras editar: `git add . && git commit -m "update" && git push`.

## Reglas de contenido (importante)

- **No añadir** material de conciencia (Regulador Huérfano, antropomorfismo, TinyRobots) — decisión estratégica para candidaturas de alineamiento.
- Verificar cualquier cifra nueva contra el README del repo correspondiente antes de publicar.
- Mantenerlo en inglés.
