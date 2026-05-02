<!--
Plantilla de AGENTS.md: aplicación Next.js con App Router. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Los nombres de los scripts salen de tu package.json:
   si alguno no existe, cámbialo o bórralo. Con npm o yarn, cambia pnpm en todo el fichero.
3. Next.js cambia comportamientos entre versiones mayores (caché, firma de las páginas,
   nombre del fichero de middleware). Por eso varias reglas remiten a un fichero de
   referencia de tu proyecto: elige uno que esté bien hecho y pon su ruta.
4. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-de-la-aplicacion>

<que-hace-la-aplicacion-y-para-quien>. Next.js <version-de-next> con App Router, React <version-de-react>, TypeScript en modo estricto y <base-de-datos-o-api-de-la-que-depende>.

## Comandos

```bash
pnpm install                                   # dependencias
pnpm dev                                       # servidor de desarrollo en http://localhost:3000
pnpm build                                     # build de producción; falla con errores de tipos
pnpm start                                     # servir el build
pnpm typecheck                                 # tipos, sin generar ficheros
pnpm lint                                      # ESLint
pnpm format                                    # Prettier
pnpm test                                      # tests unitarios (Vitest)
pnpm vitest run <ruta-del-fichero-de-test>     # un fichero
pnpm test:e2e                                  # tests de extremo a extremo (Playwright)
pnpm playwright test e2e/<nombre-del-flujo>.spec.ts   # un flujo
pnpm add <nombre-del-paquete>                  # añadir una dependencia (pregunta antes)
```

## Mapa del repositorio

```text
app/                       rutas: cada carpeta es un segmento de la URL
  layout.tsx               layout raíz
  (<grupo>)/               grupo de rutas: organiza, no cambia la URL
  <segmento>/
    page.tsx               página; componente de servidor por defecto
    loading.tsx            estado de carga del segmento
    error.tsx              límite de error; siempre componente de cliente
    actions.ts             acciones de servidor del segmento
  api/<recurso>/route.ts   manejadores de ruta, para consumidores externos y webhooks
components/                componentes compartidos; los de cliente llevan "use client"
lib/                       acceso a datos, sesión y utilidades de servidor
e2e/                       tests de Playwright
public/                    ficheros estáticos
next.config.ts
```

## Convenciones

- Un componente es de servidor mientras no necesite estado, efectos o API del navegador. `"use client"` va en la hoja que lo necesita, no en la página ni en el layout.
- Los datos se leen en componentes de servidor llamando a funciones de `lib/`. Sin `fetch` dentro de `useEffect` y sin llamar por HTTP a un manejador de ruta propio desde el servidor.
- Los módulos de `lib/` que tocan la base de datos o usan secretos empiezan con `import "server-only"`.
- Solo las variables `NEXT_PUBLIC_*` llegan al navegador, y quedan fijadas en el build. Ningún secreto lleva ese prefijo.
- Las mutaciones son acciones de servidor en `actions.ts`. Cada acción valida su entrada con <libreria-de-validacion> y comprueba la sesión y los permisos: una acción es un endpoint público aunque no lo parezca.
- Tras una mutación, invalida lo que ha cambiado con `revalidatePath` o `revalidateTag`.
- No des por hecho el comportamiento de la caché, que cambia entre versiones mayores. Declara de forma explícita si una lectura se cachea y cuándo se revalida, siguiendo el patrón de <fichero-de-referencia-de-acceso-a-datos>.
- La firma de `page.tsx` y `layout.tsx` (cómo llegan `params` y `searchParams`) se copia de <pagina-de-referencia>. No la escribas de memoria.
- Navegación con `next/link` y con `useRouter` de `next/navigation`, nunca de `next/router`. En el servidor, `redirect()` y `notFound()`.
- Imágenes con `next/image` y fuentes con `next/font`. Los metadatos se exportan con `metadata` o `generateMetadata`, sin etiquetas escritas a mano en el `head`.
- Las props que pasan de un componente de servidor a uno de cliente son serializables: ni funciones ni instancias de clases.
- La comprobación de sesión se hace junto a los datos, en `lib/`. El middleware no es la única barrera.
- No añadas `export const dynamic = "force-dynamic"` para tapar un error de build. Averigua qué lectura lo provoca.
- No crees un directorio `pages/`: el proyecto usa solo App Router.

## Pruebas

- Vitest con Testing Library para componentes de cliente y para las funciones de `lib/`.
- Los componentes de servidor asíncronos y los flujos completos se prueban con Playwright en `e2e/`.
- Las acciones de servidor se prueban como funciones: entrada inválida, usuario sin permiso y caso correcto.
- Los tests de extremo a extremo buscan por rol y por texto visible, y crean sus propios datos.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(checkout): revalidate cart after payment`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `pnpm-lock.yaml` a mano: cambia solo a través de `pnpm add`.
- `.next/`, `.env` y cualquier fichero `.env.*` con valores reales.
- <ruta-del-pipeline-de-ci-y-del-despliegue>.

Pregunta antes de:

- Añadir una dependencia. Di cuál, para qué y si se ejecuta en servidor o en cliente.
- Cambiar `next.config.ts`, el fichero de middleware de la raíz o las cabeceras de seguridad.
- Cambiar una URL pública, un manejador de `app/api/` que usen terceros o el esquema de datos.
- Tocar autenticación o autorización.

## Terminado significa

- `pnpm typecheck`, `pnpm lint`, `pnpm test` y `pnpm build` terminan sin errores.
- Si el cambio afecta a un flujo cubierto en `e2e/`, su test de Playwright pasa.
- No quedan `console.log`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
