# 1. Cómo leen los agentes tus instrucciones

Un `AGENTS.md` no es documentación. Es texto que la herramienta pega en el contexto del modelo al empezar cada sesión, antes de tu primera petición. Para escribirlo bien necesitas saber tres cosas: qué ficheros se cargan, en qué orden y cuánto cabe. Este capítulo responde a las tres para Codex y para Claude Code, y termina con una tabla de qué otras herramientas leen `AGENTS.md`.

Los datos están comprobados a 7 de diciembre de 2026 contra la documentación oficial de cada herramienta y, en el caso de Codex, contra la versión 0.169.0 del CLI. Cuando un comportamiento se ha observado en esa versión pero la documentación no lo recoge, lo digo. Estas herramientas cambian rápido: si algo de aquí decide una cuestión importante para tu equipo, compruébalo en la documentación oficial antes de darlo por bueno.

## Lo que tienen en común

`AGENTS.md` es Markdown sin más. No tiene esquema, ni frontmatter, ni secciones obligatorias, ni número de versión. El sitio del estándar lo dice así: es Markdown corriente, puedes usar los títulos que quieras y el agente lee el texto que le des. Lo mantiene la Agentic AI Foundation, bajo la Linux Foundation. Un «AGENTS.md conforme al estándar» es un fichero Markdown con ese nombre.

De ahí salen dos consecuencias que condicionan todo lo demás.

La primera: tus instrucciones son contexto, no configuración. Nada obliga al modelo a cumplirlas. En Codex 0.169.0, de hecho, el contenido llega como un mensaje de usuario y no como mensaje de sistema. Una regla se cumple porque está bien escrita y porque no compite con otras cincuenta, no porque esté en un fichero con nombre oficial. Lo que tenga que cumplirse siempre se impone con una herramienta: un test, un linter o un hook. El capítulo 4 trata ese reparto.

La segunda: cada línea ocupa sitio en un espacio limitado. Los dos límites que vas a ver en este capítulo, 32 KiB en Codex y 200 líneas en Claude Code, son la razón de que el resto de la guía insista en recortar.

## Codex: qué carga y en qué orden

Codex construye la cadena de instrucciones en tres pasos.

| Paso | Ámbito | Qué lee |
|---|---|---|
| 1 | Global | `AGENTS.override.md` de tu directorio de Codex si existe; si no, su `AGENTS.md`. Solo el primero que no esté vacío. El directorio es `~/.codex` salvo que definas `CODEX_HOME` |
| 2 | Proyecto | Desde la raíz del proyecto hasta el directorio de trabajo. En cada directorio: `AGENTS.override.md`, luego `AGENTS.md`, luego los nombres alternativos configurados. Como mucho un fichero por directorio |
| 3 | Unión | Concatena todo, empezando por la raíz. Lo que aparece después no anula lo anterior: solo va detrás en el texto |

Los detalles que cambian cómo escribes:

- La raíz del proyecto es el antecesor más cercano que contiene `.git` (se puede cambiar con `project_root_markers`). Si no hay raíz, Codex solo mira el directorio actual.
- Codex se detiene en el directorio de trabajo. Los ficheros de directorios más profundos o hermanos no se cargan, ni al principio ni cuando el agente edita allí.
- La cadena se construye una vez por ejecución. Si editas un `AGENTS.md` con la sesión abierta, esa sesión no se entera.
- Un `AGENTS.override.md` sustituye al `AGENTS.md` de su mismo directorio. No sustituye a los de los directorios superiores.
- No hay sintaxis de importación. El cargador lee los bytes del fichero tal cual (comprobado en el código de la versión 0.169.0). Una línea como `@docs/reglas.md` es texto y nada más.
- `/init` escribe un `AGENTS.md` de partida en el directorio actual.
- En la versión 0.169.0, un proyecto marcado de forma explícita como no confiable no recibe ningún `AGENTS.md` de proyecto; el global sí se carga. La página de documentación de `AGENTS.md` no lo menciona.

Un ejemplo. Con este árbol, y lanzando Codex dentro de `apps/api`:

```text
tienda/                    contiene .git: es la raíz del proyecto
├── AGENTS.md              se carga, primero
├── apps/
│   ├── api/
│   │   ├── AGENTS.md      se carga, después del de la raíz
│   │   └── src/pagos/
│   │       └── AGENTS.md  no se carga: está por debajo del directorio de trabajo
│   └── web/
│       └── AGENTS.md      no se carga: es un directorio hermano
└── docs/
```

Si lanzas Codex en la raíz, solo se carga el `AGENTS.md` de la raíz. El sitio desde el que arrancas decide qué instrucciones ve el agente.

### El límite de tamaño de Codex

| Clave de `config.toml` | Valor por defecto | Qué hace |
|---|---|---|
| `project_doc_max_bytes` | `32768` (32 KiB) | Presupuesto en bytes para los ficheros de proyecto |
| `project_doc_fallback_filenames` | `[]` | Nombres que se prueban después de `AGENTS.md` en cada directorio |
| `project_root_markers` | `[".git"]` | Qué marca la raíz del proyecto |

El presupuesto es uno para todos los ficheros de proyecto juntos, no uno por fichero. En una prueba con la versión 0.169.0, con un fichero raíz de 40 KB y un fichero anidado pequeño, el de la raíz se cortó en el byte 32.768 y el anidado desapareció entero. El fichero global queda fuera de ese presupuesto. La documentación de Codex se contradice en este punto (una página habla del tamaño combinado y otra de cada fichero), así que tómalo como comportamiento observado en esa versión.

La consecuencia práctica no depende del matiz: un fichero raíz largo se come el sitio de los anidados, que son justo los que contienen las reglas más específicas. Y el corte es silencioso. Nadie te avisa de que la mitad de tus instrucciones no ha llegado.

Puedes subir el límite en tu configuración:

```toml
# ~/.codex/config.toml
project_doc_max_bytes = 65536
```

No lo recomiendo como solución. Esa clave vive en la configuración de cada persona, no en el repositorio, así que tus compañeros seguirán con 32 KiB. Acorta el fichero.

Para ver qué recibe el modelo, la versión 0.169.0 tiene un comando que funciona sin conexión e imprime la entrada completa:

```bash
codex debug prompt-input "hola"
```

Busca en la salida el bloque de instrucciones y comprueba que están todos los ficheros que esperas y que el último no aparece cortado.

## Claude Code: qué carga y en qué orden

Claude Code lee `CLAUDE.md`, y tiene más sitios donde buscar.

| Ámbito | Fichero | Para qué |
|---|---|---|
| Proyecto | `CLAUDE.md` o `.claude/CLAUDE.md` en la raíz | Instrucciones del equipo, versionadas |
| Local | `CLAUDE.local.md` en la raíz | Notas tuyas sobre ese proyecto, sin versionar |
| Usuario | `~/.claude/CLAUDE.md` | Tus preferencias en todos los proyectos |
| Gestionado | Un `CLAUDE.md` que despliega la organización | Política corporativa; no se puede excluir |
| Reglas | `.claude/rules/*.md` | Reglas sueltas, opcionalmente limitadas a rutas |

Cómo recorre los directorios:

- Al empezar, lee los ficheros del directorio de trabajo y de sus directorios superiores.
- Los de subdirectorios se cargan bajo demanda, cuando Claude lee ficheros dentro de ellos.

Fíjate en la diferencia con Codex: en Claude Code, un `CLAUDE.md` que está por debajo del directorio de trabajo sí puede acabar en el contexto, pero solo cuando el agente toca esa zona. El orden exacto en que se combinan los ámbitos no lo afirmo aquí porque no lo he podido verificar: si te importa, consúltalo en la página de memoria de la documentación de Claude Code.

### Importaciones

Un `CLAUDE.md` puede incluir otros ficheros con `@ruta`:

```markdown
@AGENTS.md
@docs/convenciones-de-api.md
```

- Las rutas relativas se resuelven desde el fichero que contiene la importación, no desde el directorio de trabajo.
- Un fichero importado puede importar otros, hasta cuatro saltos.
- Dentro de un bloque de código o entre comillas invertidas, `@ruta` no importa nada. Así se cita una ruta sin cargarla.
- La primera vez que un `CLAUDE.md` de proyecto importa algo de fuera del directorio de trabajo, Claude Code pide aprobación.
- Importar no ahorra contexto. El fichero importado se carga entero junto al que lo importa.

El último punto se olvida a menudo. Partir un `CLAUDE.md` de 600 líneas en seis ficheros importados deja las mismas 600 líneas en el contexto.

### Tamaño

- El objetivo que da la documentación es menos de 200 líneas por `CLAUDE.md`. Más líneas consumen contexto y reducen el grado en que se siguen las instrucciones.
- Los comentarios HTML de bloque se eliminan antes de enviar el fichero al modelo, salvo los que están dentro de bloques de código. Puedes dejar notas para personas sin gastar contexto en Claude Code. En Codex, que lee los bytes tal cual, esos comentarios sí cuentan.
- Un `CLAUDE.md` de más de 4 MiB se omite.

### Reglas por rutas

Todo `.md` dentro de `.claude/rules/` se descubre, también en subcarpetas. Sin frontmatter, la regla se carga siempre. Con `paths`, solo cuando Claude lee, escribe o edita un fichero que coincide con alguno de los patrones:

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# Reglas de la API
- Valida la entrada en todos los endpoints.
```

Los patrones son relativos al directorio que contiene `.claude/`. Las reglas de `~/.claude/rules/` valen para todos tus proyectos. El capítulo 3 explica cuándo conviene una regla por rutas y cuándo un fichero anidado.

### AGENTS.md en Claude Code

Claude Code lee `AGENTS.md` de forma nativa desde la versión 2.1.277, con condiciones:

| Situación | Qué lee Claude Code por defecto |
|---|---|
| Solo hay `AGENTS.md` | `AGENTS.md` |
| Hay `CLAUDE.md` y `AGENTS.md` | Solo `CLAUDE.md` |
| Hay `AGENTS.md` y alguien crea `CLAUDE.local.md` | Solo `CLAUDE.local.md`: deja de leer `AGENTS.md` |
| `CLAUDE.md` contiene la línea `@AGENTS.md` | Los dos, y `AGENTS.md` una sola vez |

La comprobación mira el directorio de trabajo y todos los superiores. No cuentan para ella `~/.claude/CLAUDE.md`, el fichero gestionado ni `.claude/rules/`, que se cargan junto a `AGENTS.md`. El comportamiento se cambia en el ajuste «Project instructions» de `/config`, cuyo valor `claude-md-and-agents-md` hace que se lean los dos.

Además, la documentación advierte de que hay sesiones en las que la lectura nativa no está disponible, y para ellas recomienda la importación desde `CLAUDE.md`. Claude Code no lee `AGENTS.local.md`, `AGENTS.override.md` ni nada que esté dentro de un directorio `.agents/`.

## Ficheros anidados: «gana el más cercano» no significa lo mismo en todas partes

El estándar dice que los agentes leen el fichero más cercano en el árbol y que ese tiene prioridad. Es una descripción, no algo que todas las herramientas implementen igual:

- Codex concatena de la raíz al directorio de trabajo y no lee nada por debajo.
- Antigravity lee los directorios superiores hasta la raíz del repositorio y tampoco carga subcarpetas.
- Claude Code, Kilo Code, opencode y el CLI de Devin cargan los ficheros de subdirectorios de forma perezosa, cuando el agente toca ficheros allí.

Para escribir, esto se traduce en una regla: no cuentes con que un fichero anidado esté cargado. El fichero raíz tiene que bastar por sí solo para trabajar sin romper nada, y lo que sea crítico (qué no tocar, qué exige permiso) va en la raíz. Los anidados afinan; no protegen.

## Qué herramientas leen AGENTS.md

«Sin configurar» significa que la herramienta lo lee con su configuración de fábrica. «No consta» significa que su documentación solo habla de la raíz del proyecto.

| Herramienta | Lee `AGENTS.md` sin configurar | Ficheros anidados | Observaciones |
|---|---|---|---|
| OpenAI Codex CLI | Sí | De la raíz al directorio de trabajo | Detallado arriba |
| Claude Code | Sí desde la versión 2.1.277, si no hay `CLAUDE.md` ni `CLAUDE.local.md` | Superiores al empezar; subdirectorios al leer | Detallado arriba |
| Cursor | Sí | Sí | También `.cursor/rules/*.mdc`. Su documentación se sirve ahora con el nombre «Grok Build» |
| GitHub Copilot, agente en la nube | Sí | Sí, gana el más cercano | También lee `CLAUDE.md` o `GEMINI.md` de la raíz |
| GitHub Copilot CLI | Sí | Sí | También `CLAUDE.md` y `GEMINI.md` |
| Copilot en VS Code | Sí | Sí | El modo local, que se retira en febrero de 2027, solo lee la raíz salvo que actives `chat.useNestedAgentsMdFiles` |
| Gemini CLI | No: por defecto solo `GEMINI.md` | Los del nombre configurado | Requiere configuración (abajo) |
| Google Antigravity | Sí | Superiores hasta la raíz; subcarpetas no | También `GEMINI.md` y `.agents/rules/*.md` |
| Google Jules | Sí, en la raíz | No consta | |
| Aider | No | No | Hay que pasarle el fichero (abajo) |
| Zed | Sí, pero usa solo el primer fichero que encuentra y `AGENTS.md` es el séptimo | No consta | Antes mira `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md` y `AGENT.md` |
| Devin Desktop (antes Windsurf) | Sí | Sí | También `AGENTS.local.md` y `.devin/rules/` |
| Devin, en la nube y CLI | Sí | Sí | |
| JetBrains Junie | Sí | No consta | Mira antes `.junie/AGENTS.md` |
| Amp | Sí | Sí, directorio actual y superiores | Si no hay, usa `AGENT.md` o `CLAUDE.md` |
| Cline | Sí, en la raíz | No consta | |
| Kilo Code | Sí | Sí, de forma perezosa | No se puede desactivar |
| opencode | Sí | Sí | Si no hay, usa `CLAUDE.md` |
| Factory Droid | Sí | Sí | También `CLAUDE.md` |
| Warp | Sí | Sí | Si en un directorio hay `WARP.md`, gana ese |
| Kiro | Sí | Sí | También `.kiro/steering/*.md` |
| goose | Sí | Sí | |

Las dos que necesitan una línea de configuración:

```json
{ "context": { "fileName": ["AGENTS.md", "GEMINI.md"] } }
```

Eso va en `.gemini/settings.json` y hace que Gemini CLI lea también `AGENTS.md`. En Aider, se le pasa el fichero al arrancar:

```bash
aider --read AGENTS.md
```

Dos avisos sobre esta tabla. Si tu repositorio conserva ficheros de reglas antiguos como `.cursorrules` o `.rules`, Zed usará esos y no verá tu `AGENTS.md`: bórralos al migrar. Y la lista de herramientas que publica el sitio del estándar no sirve como prueba de compatibilidad: en la fecha de esta guía sigue incluyendo un producto ya cerrado y no incluye Claude Code. Fíate de la documentación de cada herramienta.

## Lo que este capítulo cambia en tu forma de escribir

1. La raíz, corta. El límite de Codex es conjunto y el corte no avisa; el objetivo de Claude Code son 200 líneas.
2. Una sola fuente. `AGENTS.md` lo leen casi todas; `CLAUDE.md` debe importarlo en lugar de copiarlo. El capítulo 3 lo desarrolla.
3. Lo crítico, en la raíz. Un anidado puede no estar cargado según la herramienta y el directorio de arranque.
4. Sesión nueva después de editar. Codex construye la cadena una vez por ejecución.
5. Comprueba lo que se carga en lugar de suponerlo.

El siguiente capítulo trata de qué merece ocupar ese espacio.
