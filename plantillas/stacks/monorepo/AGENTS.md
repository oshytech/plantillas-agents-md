<!--
Plantilla de AGENTS.md: raíz de un monorepo con pnpm y Turborepo. OshyTech, https://oshy.tech

Reparto entre este fichero y los anidados:
- Este va en la raíz y contiene solo lo que vale para todo el repositorio: cómo instalar,
  cómo lanzar una tarea en un paquete, qué depende de qué y los límites comunes.
- Cada aplicación o paquete con reglas propias lleva su AGENTS.md con sus comandos y sus
  convenciones. No repite nada de este fichero.
- Mantén corta la raíz. Codex une los ficheros desde la raíz hasta el directorio donde lo
  lanzas y aplica al conjunto un límite de tamaño (32 KiB por defecto, comprobado en la
  versión 0.169.0): una raíz larga deja fuera a los anidados. Tampoco lee por debajo de
  ese directorio.
- Para Claude Code, pon junto a cada AGENTS.md anidado un CLAUDE.md cuya única línea sea
  la importación `@AGENTS.md`.

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Con otra herramienta (Nx, workspaces de npm, Gradle),
   cambia los comandos y conserva el reparto.
3. Borra las reglas que no apliquen a tu repositorio y este comentario.
-->
# <nombre-del-repositorio>

<que-contiene-el-monorepo-y-para-quien>. Monorepo con pnpm workspaces y Turborepo: <numero-de-aplicaciones> aplicaciones en `apps/` y librerías internas en `packages/`.

## Comandos

Todo se lanza desde la raíz.

```bash
pnpm install                                           # dependencias de todo el repositorio
pnpm turbo run build                                   # build de todo, en orden de dependencias
pnpm turbo run test lint typecheck                     # comprobaciones de todo
pnpm --filter <nombre-del-paquete> dev                 # arrancar una aplicación
pnpm --filter <nombre-del-paquete> test                # tests de un paquete
pnpm --filter <nombre-del-paquete> exec vitest run <ruta-del-fichero-de-test>   # un fichero de test
pnpm --filter '<nombre-del-paquete>...' build          # un paquete y todo aquello de lo que depende
pnpm turbo run test --filter='...[origin/main]'        # solo lo afectado por tus cambios
pnpm format                                            # Prettier en todo el repositorio
pnpm --filter <nombre-del-paquete> add <dependencia>   # añadir una dependencia a un paquete (pregunta antes)
```

Mientras trabajas en un paquete, lanza solo sus tareas con el filtro.

## Mapa del repositorio

```text
apps/
  <aplicacion-web>/        aplicación desplegable; tiene su propio AGENTS.md
  <aplicacion-api>/        aplicación desplegable; tiene su propio AGENTS.md
packages/
  <paquete-de-interfaz>/   componentes compartidos
  <paquete-de-dominio>/    tipos y lógica compartidos entre aplicaciones
  <paquete-de-configuracion>/   configuración común de TypeScript y ESLint
turbo.json                 tareas, dependencias entre tareas y caché
pnpm-workspace.yaml        qué carpetas son paquetes
```

Las aplicaciones dependen de los paquetes. Un paquete no importa de una aplicación, y entre paquetes no hay ciclos.

## Instrucciones por paquete

Antes de editar dentro de `apps/<nombre>/` o `packages/<nombre>/`, lee el `AGENTS.md` de esa carpeta si existe. En ese paquete, lo que diga ese fichero prevalece sobre este.

| Carpeta | Tiene instrucciones propias sobre |
|---|---|
| `apps/<aplicacion-web>/` | <temas-que-cubre> |
| `apps/<aplicacion-api>/` | <temas-que-cubre> |
| `packages/<paquete-de-interfaz>/` | <temas-que-cubre> |

## Convenciones

- Las dependencias se instalan desde la raíz y hay un solo fichero de bloqueo. No ejecutes `npm install` ni `yarn` dentro de un paquete.
- Un paquete interno se declara como `"workspace:*"` y se importa por su nombre (`@<ambito>/<paquete>`). Nunca con una ruta relativa que salga del paquete, como `../../packages/`.
- De un paquete solo se importa lo que publica en el campo `exports` de su `package.json`. Sin imports a sus ficheros internos.
- Una tarea toca un paquete. Si para resolverla necesitas cambiar otro, dilo antes de hacerlo.
- Si cambias la API pública de un paquete compartido, actualiza todos sus consumidores en el mismo cambio y lanza las comprobaciones de todo el repositorio.
- Las tareas se lanzan a través de Turborepo para que se respeten el orden y la caché. Una tarea nueva se declara en `turbo.json` con sus salidas.
- Una misma dependencia externa tiene la misma versión en todos los paquetes: <mecanismo-para-alinear-versiones>.
- La configuración de TypeScript y ESLint se hereda de `packages/<paquete-de-configuracion>/`. No la copies ni la redefinas en cada paquete.
- Cada aplicación documenta sus variables en su propio `.env.example`. No hay variables de entorno compartidas en la raíz.

## Pruebas

- Los tests viven en cada paquete y se lanzan con el filtro. Las reglas de cómo se escriben están en el `AGENTS.md` del paquete.
- Un paquete compartido se prueba por su API pública, no por sus ficheros internos.
- Antes de terminar un cambio en `packages/`, lanza también los tests de los paquetes que dependen de él: es el comando con `...[origin/main]`.
- Un bug corregido lleva el test que lo reproduce, en el paquete donde estaba el fallo.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits en formato Conventional Commits con el paquete como ámbito: `fix(<nombre-del-paquete>): <descripcion-en-ingles>`.
- Un commit no mezcla cambios de paquetes sin relación.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `pnpm-lock.yaml` a mano: cambia solo a través de `pnpm install` o del comando para añadir dependencias.
- `turbo.json`, `pnpm-workspace.yaml` y <ruta-del-pipeline-de-ci> sin preguntar.
- Paquetes que no forman parte de la tarea.

Pregunta antes de:

- Crear un paquete o una aplicación, o mover código de un paquete a otro.
- Añadir o actualizar una dependencia, en cualquier paquete.
- Cambiar la API pública de un paquete de `packages/`.
- Cambiar la configuración compartida de TypeScript, ESLint o el build.

## Terminado significa

- Las comprobaciones de lo afectado por el cambio (tests, lint y tipos) terminan sin errores.
- Si has tocado un paquete compartido, también pasan las de sus consumidores.
- El cambio no añade imports entre paquetes que salten el campo `exports`.
- Has resumido qué paquetes has tocado, cómo lo has probado y qué queda pendiente.
