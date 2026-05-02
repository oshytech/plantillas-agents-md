<!--
Plantilla de AGENTS.md: sitio con Astro. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Los nombres de los scripts salen de tu package.json:
   si alguno no existe, cámbialo o bórralo. Con npm o yarn, cambia pnpm en todo el fichero.
3. El fichero que define las colecciones de contenido cambia de sitio según la versión
   de Astro. Pon la ruta que tenga tu proyecto en el marcador correspondiente.
4. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-sitio>

<que-es-el-sitio-y-para-quien>. Astro <version-de-astro> con salida <estatica-o-de-servidor>, contenido en Markdown y despliegue en <plataforma-de-despliegue>.

## Comandos

```bash
pnpm install                          # dependencias
pnpm dev                              # servidor de desarrollo en http://localhost:4321
pnpm astro check                      # tipos y diagnóstico de los ficheros .astro
pnpm lint                             # ESLint
pnpm format                           # Prettier con el plugin de Astro
pnpm test                             # tests unitarios (Vitest), si el proyecto los tiene
pnpm vitest run <ruta-del-fichero-de-test>   # un fichero de test
pnpm build                            # genera el sitio en dist/; valida contenido y rutas
pnpm preview                          # servir el build en local
pnpm astro add <nombre-de-la-integracion>    # añadir una integración (pregunta antes)
```

El build es la comprobación principal: falla si una entrada no cumple su esquema o si una ruta dinámica no puede generarse.

## Mapa del repositorio

```text
src/
  pages/               rutas por fichero: .astro, .md y endpoints .ts
  layouts/             layouts de página: head, cabecera y pie
  components/          componentes .astro; los de framework, solo si hay interacción
  content/             colecciones de contenido: una carpeta por colección
  assets/              imágenes que Astro optimiza
  styles/              estilos globales y variables de diseño
public/                ficheros que se sirven tal cual: favicon, robots.txt
astro.config.mjs
```

El esquema de cada colección se define en `<fichero-de-configuracion-de-colecciones>`.

## Convenciones

- Astro no envía JavaScript al navegador salvo que se lo pidas. El código entre las vallas `---` de un `.astro` se ejecuta en el build o en el servidor: ahí no existen `window` ni `document`.
- Un componente de <framework-de-interfaz> se queda en HTML estático si no lleva una directiva `client:*`. Usa la más perezosa que sirva: `client:visible` o `client:idle` antes que `client:load`.
- No hidrates lo que no tiene interacción. Para un comportamiento pequeño basta una etiqueta `script` dentro del `.astro`.
- Las props que recibe una isla son serializables: no le pases funciones.
- No conviertas un componente `.astro` en uno de framework para poder usar estado. Pregunta antes.
- El contenido se lee con `getCollection()` y `getEntry()`, no con `import.meta.glob` ni con lectura de ficheros.
- Un campo nuevo en el frontmatter se añade antes al esquema de su colección. El frontmatter que no cumple el esquema rompe el build, y así debe seguir.
- El nombre de fichero de una entrada es su URL. No renombres ni muevas contenido publicado sin añadir la redirección en `astro.config.mjs`.
- Las imágenes del sitio viven en `src/assets/` y se pintan con `Image` o `Picture` de `astro:assets`, siempre con `alt`. `public/` es para lo que necesita una URL fija.
- Los estilos de un `.astro` son locales al componente. `is:global` solo en layouts.
- En un `.astro` el atributo es `class`, no `className`, y no hay hooks. Las props se tipan con `interface Props`.
- `set:html` solo con contenido propio, nunca con texto que venga de fuera.
- Toda página usa un layout que define título, descripción y URL canónica. Los enlaces internos respetan la opción `trailingSlash` del proyecto.
- En el cliente solo existen las variables de entorno con prefijo `PUBLIC_`, y son públicas.
- Una ruta dinámica en salida estática necesita `getStaticPaths()`.

## Pruebas

- La validación del contenido la hace el build. Tras tocar contenido, esquemas o rutas, ejecuta el build completo.
- `pnpm astro check` detecta props mal tipadas y errores en las plantillas.
- Las funciones de `src/` con lógica propia (fechas, orden, filtros) tienen tests unitarios junto al código.
- Tras un cambio visual, revisa la página en el navegador con el build servido en local, en ancho de móvil y de escritorio.
- Comprueba que no hay enlaces internos rotos con <herramienta-de-comprobacion-de-enlaces>.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits. El contenido nuevo usa el tipo `content`: `content: add post about feature flags`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `pnpm-lock.yaml` a mano ni el directorio `dist/`.
- El texto de las entradas publicadas en `src/content/`, salvo que la tarea sea editar ese contenido.
- `.env` y <ruta-del-pipeline-de-ci-y-del-despliegue>.

Pregunta antes de:

- Añadir una integración, un adaptador o una dependencia.
- Cambiar el modo de salida, añadir `export const prerender = false` o tocar `astro.config.mjs`.
- Cambiar una URL publicada, la estructura de una colección o los metadatos de SEO del layout.
- Añadir un script de terceros: analítica, anuncios o widgets.

## Terminado significa

- `pnpm astro check` y `pnpm build` terminan sin errores ni avisos nuevos.
- Has revisado en el navegador las páginas afectadas.
- No has añadido JavaScript de cliente que la tarea no pedía.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
