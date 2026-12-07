# Plantillas AGENTS.md y CLAUDE.md

Versión 1.0.0. Publicado por OshyTech (`https://oshy.tech`). Gratuito, con licencia MIT.

Plantillas para escribir las instrucciones de tu repositorio de forma que Claude Code y Codex las lean y las cumplan, una guía que explica por qué están escritas así y un auditor que puntúa tu fichero y te dice qué arreglar.

El planteamiento es uno: las instrucciones del proyecto viven en `AGENTS.md` y `CLAUDE.md` se limita a importarlo con `@AGENTS.md`. Así mantienes un solo texto y las dos herramientas leen lo mismo. El capítulo 3 de la guía explica el motivo y los casos en los que conviene otra cosa.

## Qué necesitas

- Un repositorio en el que trabajes con Claude Code, con Codex o con los dos.
- `bash` para el instalador. Funciona con la versión 3.2 que trae macOS.
- Python 3.9 o posterior para el auditor. Solo usa la biblioteca estándar: no hay nada que instalar. Las pruebas se han ejecutado con Python 3.9 y 3.10.

## Uso en cinco minutos

Descarga el repositorio con `git clone https://github.com/oshytech/plantillas-agents-md.git` y lanza los comandos desde su carpeta. Sustituye `<ruta-de-tu-proyecto>` por la carpeta de tu repositorio.

1. Mira qué stacks hay y elige el más parecido al tuyo:

   ```bash
   bash herramientas/instalar-plantilla.sh --listar
   ```

2. Comprueba qué haría el instalador, sin tocar nada:

   ```bash
   bash herramientas/instalar-plantilla.sh --dry-run node-typescript-api <ruta-de-tu-proyecto>
   ```

3. Instala. Copia el `AGENTS.md` del stack y crea un `CLAUDE.md` que lo importa:

   ```bash
   bash herramientas/instalar-plantilla.sh node-typescript-api <ruta-de-tu-proyecto>
   ```

4. Abre el `AGENTS.md` de tu proyecto. Sustituye cada marcador `<descripcion-en-minusculas>` por el dato real, ejecuta una vez cada comando y borra lo que no aplique. Borra también el comentario inicial.

5. Pasa el auditor y corrige lo que señale:

   ```bash
   python3 herramientas/auditar-instrucciones.py --raiz <ruta-de-tu-proyecto> <ruta-de-tu-proyecto>/AGENTS.md <ruta-de-tu-proyecto>/CLAUDE.md
   ```

Si ningún stack se parece al tuyo, parte de `plantillas/base/AGENTS.minimo.md` y añade secciones desde `bloques/`.

El instalador no sobrescribe un `AGENTS.md` que ya exista. Si tienes uno, empieza por auditarlo y compáralo con la plantilla de tu stack antes de decidir qué conservas.

## Índice

| Carpeta | Qué hay |
|---|---|
| `guia/` | Cinco capítulos y una lista de comprobación de veintiséis puntos |
| `plantillas/base/` | `AGENTS.minimo.md`, `AGENTS.completo.md`, `CLAUDE.md` que importa `AGENTS.md`, `CLAUDE.personal.md` y `CLAUDE.local.md` |
| `plantillas/stacks/` | Doce plantillas de `AGENTS.md`, una por stack |
| `plantillas/anidadas/` | Cuatro `AGENTS.md` para subdirectorios: `tests`, `migraciones`, `frontend` y `docs` |
| `plantillas/reglas-claude/` | Tres ejemplos de reglas de `.claude/rules/` limitadas por rutas: `tests.md`, `migraciones.md` y `api.md` |
| `bloques/` | Diez secciones sueltas, cada una en variante breve y detallada |
| `herramientas/` | `auditar-instrucciones.py`, `instalar-plantilla.sh` y sus pruebas |
| `ejemplos/antes-despues/` | Un `AGENTS.md` con los defectos habituales, el mismo corregido y el comentario cambio a cambio |

### La guía

| Capítulo | De qué trata |
|---|---|
| `guia/00-guia-rapida.md` | Lo esencial en una página, si tienes prisa |
| `guia/01-como-leen-los-agentes-tus-instrucciones.md` | Qué ficheros carga cada herramienta, en qué orden y con qué límites de tamaño |
| `guia/02-que-poner-y-que-no.md` | Qué líneas cambian lo que hace el agente y cuáles solo ocupan sitio |
| `guia/03-agents-md-y-claude-md-juntos.md` | Cómo mantener un solo texto para las dos herramientas |
| `guia/04-mantenerlas-vivas.md` | Cuándo se añade una regla, cuándo se borra y cómo se revisa |
| `guia/05-errores-frecuentes.md` | Doce errores con su síntoma, su causa y su corrección |
| `guia/lista-de-comprobacion.md` | Veintiséis comprobaciones de sí o no |

Si solo vas a leer uno, lee el capítulo 2.

### Los stacks

| Carpeta en `plantillas/stacks/` | Para qué proyecto |
|---|---|
| `spring-boot-java` | Servicio Spring Boot en Java, con Maven |
| `spring-boot-kotlin` | Servicio Spring Boot en Kotlin, con Gradle |
| `go-servicio` | Servicio en Go |
| `python-fastapi` | API con FastAPI |
| `python-datos` | Pipeline de datos en Python |
| `node-typescript-api` | API con Node y TypeScript |
| `react-vite` | Aplicación React con Vite |
| `nextjs` | Aplicación Next.js |
| `astro` | Sitio con Astro |
| `monorepo` | Monorepo con varios paquetes |
| `libreria` | Librería publicada (el ejemplo es un paquete de npm en TypeScript) |
| `legacy` | Proyecto heredado, sin suposiciones sobre el lenguaje |

Todas tienen la misma forma: descripción en dos líneas, comandos, mapa del repositorio, convenciones que un agente suele hacer mal en ese stack, pruebas, git, límites y definición de terminado. Los comandos son los habituales de cada stack y tienes que comprobarlos contra tu proyecto: una plantilla no sabe qué scripts tienes definidos.

### Las plantillas anidadas y las reglas por rutas

Un `AGENTS.md` dentro de un subdirectorio añade instrucciones que solo importan allí. Copia el de `plantillas/anidadas/<carpeta>/` al subdirectorio correspondiente de tu proyecto y pon al lado un `CLAUDE.md` con la línea `@AGENTS.md`, para que Claude Code lo lea igual que Codex.

Las reglas de `plantillas/reglas-claude/` son la alternativa propia de Claude Code: un fichero en `.claude/rules/` con un frontmatter `paths` que limita a qué ficheros se aplica. El capítulo 3 compara las dos opciones.

## El auditor

```bash
python3 herramientas/auditar-instrucciones.py [--json] [--minimo N] [--plantilla] [--raiz DIR] FICHERO...
```

Lee uno o varios ficheros, da a cada uno una nota de 0 a 100 y lista los hallazgos con su línea y su arreglo. No se conecta a nada, no modifica ningún fichero y da siempre el mismo resultado para la misma entrada.

| Opción | Qué hace |
|---|---|
| `--minimo N` | Nota mínima para aprobar. Por defecto, 70 |
| `--raiz DIR` | Raíz del repositorio. Activa la comprobación de que las rutas citadas existen |
| `--plantilla` | No penaliza los marcadores sin rellenar. Es para auditar plantillas, no tu fichero final |
| `--json` | Salida en JSON, para usarla desde otro programa |
| `--reglas` | Muestra la tabla de reglas y termina |

Sale con 0 si todos los ficheros alcanzan el mínimo, con 1 si alguno no llega y con 2 si el uso es incorrecto. Con eso basta para ponerlo en la integración continua. Copia antes el script a tu repositorio y ajusta la ruta. La licencia permite guardarlo en repositorios privados; si el tuyo es público, ejecútalo desde una copia que quede fuera de él.

```bash
python3 herramientas/auditar-instrucciones.py --minimo 80 --raiz . AGENTS.md CLAUDE.md
```

### Cómo se calcula la nota

Cada fichero empieza con 100 puntos. Cada hallazgo resta los puntos de su regla, hasta el tope de esa regla. La nota no baja de 0.

| Regla | Gravedad | Puntos por hallazgo | Tope | Qué detecta |
|---|---|---|---|---|
| `vacio` | alta | 100 | 100 | Fichero vacío o solo con espacios |
| `codificacion` | media | 10 | 10 | Fichero que no es UTF-8 válido o contiene bytes nulos |
| `tamano` | alta | 10, 20 o 40 | 40 | Más de 200 líneas (10), más de 400 (20) o más de 32.768 bytes (40) |
| `sin-comandos` | alta | 20 | 20 | Ningún bloque de código con comandos |
| `secciones` | media | 5 | 25 | Falta una sección clave: comandos, estructura, convenciones, pruebas o límites |
| `frases-vagas` | media | 4 | 20 | Frases vagas en castellano o en inglés |
| `comando-en-linea` | baja | 2 | 10 | Comando citado en el texto que no está en ningún bloque |
| `marcadores` | media | 3 | 15 | Marcadores de plantilla sin rellenar. No resta con `--plantilla` |
| `secretos` | alta | 30 | 60 | Posibles claves, tokens o contraseñas |
| `rutas-locales` | media | 8 | 16 | Rutas absolutas de una máquina concreta |
| `enfasis` | baja | 2 | 10 | Más de dos marcas de énfasis en mayúsculas o con exclamaciones |
| `duplicadas` | baja | 3 | 12 | Líneas repetidas dentro del fichero |
| `rutas-inexistentes` | media | 3 | 15 | Rutas citadas que no existen en el repositorio. Solo con `--raiz` |
| `importacion-en-agents` | media | 5 | 10 | Importaciones con `@` en un `AGENTS.md`, que Codex no resuelve |
| `claude-sin-importacion` | alta | 20 | 20 | `CLAUDE.md` que no importa el `AGENTS.md` del mismo directorio |
| `duplicado-entre-ficheros` | media | 3 | 15 | Líneas de `CLAUDE.md` que ya están en `AGENTS.md` |

Las dos últimas reglas solo actúan cuando pasas a la vez el `AGENTS.md` y el `CLAUDE.md` de un mismo directorio.

Los dos límites de tamaño salen de la documentación de las herramientas: 200 líneas es el tamaño que la documentación de Claude Code recomienda no superar en un `CLAUDE.md`, y 32.768 bytes es el valor por defecto de `project_doc_max_bytes` en Codex. El capítulo 1 da el detalle.

No todas las reglas se aplican a todos los ficheros. El auditor distingue el tipo por el nombre y el contenido: a un `CLAUDE.md` que importa `AGENTS.md`, a un fichero personal o local y a una regla con `paths` no les exige bloque de comandos ni las cinco secciones. A un `AGENTS.md` de subdirectorio tampoco, siempre que indiques la raíz con `--raiz`.

Una nota de 100 significa que el fichero no tiene ninguno de los defectos que un programa sabe detectar. Si las reglas son las adecuadas para tu proyecto lo decides tú, con la lista de comprobación.

## El instalador

```bash
bash herramientas/instalar-plantilla.sh --listar
bash herramientas/instalar-plantilla.sh [--dry-run] [--forzar] <stack> [directorio-destino]
```

- Sin directorio destino, instala en el directorio actual.
- Si ya existe un `AGENTS.md`, se detiene sin tocar nada. Con `--forzar` lo sustituye y guarda antes el anterior en `AGENTS.md.bak`.
- Crea `CLAUDE.md` solo si no existe. Si existe y no importa `AGENTS.md`, te avisa y no lo cambia.
- Con `--dry-run` dice lo que haría y no escribe nada.

## Las pruebas

Las dos herramientas traen pruebas que funcionan sin red:

```bash
python3 herramientas/tests/test_auditar.py
bash herramientas/tests/test_instalar.sh
```

Lánzalas si cambias el auditor para adaptarlo a tu equipo, por ejemplo para añadir frases a la lista de vagas.

## Versión y actualizaciones

Esta es la versión 1.0.0. Los cambios de cada versión están en `CHANGELOG.md`.

Las versiones nuevas se publican en este repositorio: actualiza tu copia con `git pull`. Antes de copiar una plantilla nueva a tu proyecto, mira en `CHANGELOG.md` qué plantillas han cambiado: las que ya adaptaste a tu proyecto no se actualizan solas.

Los datos de formato de la guía y de las plantillas se comprobaron el 7 de diciembre de 2026 contra la documentación oficial de Claude Code y de Codex y, en el caso de Codex, contra la versión 0.169.0 de su línea de comandos. Cuando un comportamiento depende de la versión, el texto lo indica.

## Licencia

MIT. El texto está en `LICENSE`. Puedes usar, adaptar y compartir las plantillas en cualquier proyecto, también comercial.
