# 3. AGENTS.md y CLAUDE.md juntos

Si en tu equipo se usa más de una herramienta, o puede usarse dentro de seis meses, tienes dos nombres de fichero para el mismo contenido. Este capítulo fija dónde vive cada cosa para que solo haya que mantener una copia.

## Una sola fuente de verdad

La regla es corta: las instrucciones del proyecto viven en `AGENTS.md`, y `CLAUDE.md` lo importa.

```markdown
@AGENTS.md

## Claude Code

- Lo que solo aplica a Claude Code, si hay algo.
```

`AGENTS.md` es el fichero que lee la mayoría de herramientas (la tabla del capítulo 1). `CLAUDE.md` es el que Claude Code busca primero. Con la importación en la primera línea, Claude Code recibe el contenido de `AGENTS.md` seguido de lo que añadas debajo, y el resto de herramientas lee `AGENTS.md` sin enterarse de que existe el otro.

Lo que no debes hacer es mantener dos ficheros con el mismo texto. Empiezan iguales, alguien corrige un comando en uno y, a las pocas semanas, cada herramienta trabaja con reglas distintas sin que nadie lo haya decidido.

### ¿Y si dejo solo AGENTS.md?

Claude Code lo lee de forma nativa desde la versión 2.1.277, así que un repositorio con solo `AGENTS.md` funciona. Pero funciona con condiciones, y todas fallan en silencio:

- Hace falta esa versión o una posterior.
- No puede haber ningún `CLAUDE.md` ni `CLAUDE.local.md` en el directorio de trabajo ni por encima. Basta con que una persona del equipo cree un `CLAUDE.local.md` para sus notas y su Claude Code dejará de leer `AGENTS.md`, sin ningún aviso.
- La documentación advierte de que en algunas sesiones la lectura nativa no está disponible.

Un `CLAUDE.md` con la importación no depende de nada de eso, y la documentación de Claude Code es la que recomienda este patrón para los casos en que la lectura nativa no está disponible. También garantiza que `AGENTS.md` no se lee dos veces aunque tengas activado el ajuste que carga ambos. Cuesta un fichero de una línea. Mi recomendación es crearlo siempre.

Un límite de lo que afirmo: cómo se comporta la importación en versiones de Claude Code anteriores a la 2.1.277 no está verificado en las fuentes de esta guía. Si tu equipo usa una versión antigua, compruébalo.

### ¿Y si dejo solo CLAUDE.md?

Entonces dependes de que cada herramienta lo acepte como alternativa. Algunas lo hacen (el agente en la nube y el CLI de Copilot, Amp, opencode o Factory Droid lo leen), pero Codex no lo busca salvo que se añada ese nombre a `project_doc_fallback_filenames` en su configuración. El nombre que cruza herramientas es `AGENTS.md`.

### El enlace simbólico

Si no tienes nada específico de Claude Code que añadir, la documentación ofrece otra vía:

```bash
ln -s AGENTS.md CLAUDE.md
```

Funciona, pero prefiero el fichero con la importación: el día que quieras añadir una línea solo para Claude Code no tienes que deshacer nada, y evitas depender de cómo trata los enlaces simbólicos cada sistema operativo del equipo.

## Qué es específico de Claude Code

Debajo de la importación va solo lo que no tendría sentido para otra herramienta:

- Referencias a skills, subagentes o comandos del proyecto que viven en `.claude/`: cuándo usar cada uno.
- Indicaciones sobre funciones propias de Claude Code, por ejemplo cuándo quieres que proponga un plan antes de editar.
- Un aviso de que existen reglas por rutas en `.claude/rules/`, si las hay.

Y no va nada que describa el código. Si una regla habla de cómo se escribe un test o de qué directorio no se toca, es del proyecto y su sitio es `AGENTS.md`, aunque hoy solo uses Claude Code. La prueba es sencilla: ¿querrías que otra herramienta también lo supiera? Si la respuesta es sí, va en `AGENTS.md`.

En muchos proyectos esta sección queda vacía, y es lo correcto. Un `CLAUDE.md` de una sola línea está terminado.

## Ficheros personales y locales

No todo lo que quieres decirle al agente es del equipo. Hay tres niveles, y mezclarlos es el origen de muchas discusiones sobre estos ficheros.

| Lo que quieres decir | Dónde va | Se versiona |
|---|---|---|
| Cómo se trabaja en este repositorio | `AGENTS.md` | Sí |
| Algo que solo aplica a Claude Code en este repositorio | `CLAUDE.md`, debajo de la importación | Sí |
| Reglas de Claude Code para un tipo de fichero | `.claude/rules/*.md` con `paths` | Sí |
| Reglas de una zona del repositorio | `AGENTS.md` anidado en esa carpeta | Sí |
| Tus preferencias en cualquier proyecto, con Claude Code | `~/.claude/CLAUDE.md` | No |
| Tus preferencias en cualquier proyecto, con Codex | `AGENTS.md` de tu directorio de Codex (`~/.codex`) | No |
| Tus notas sobre este proyecto: URL locales, tarea en curso | `CLAUDE.local.md` en la raíz | No, va en `.gitignore` |

Tres precisiones.

**El fichero personal no es para reglas del equipo.** En `~/.claude/CLAUDE.md` va cómo quieres que el agente te hable y trabaje contigo: idioma, nivel de detalle, si puede hacer commits. Si pones ahí una convención del proyecto, tu agente la cumple y el de tu compañera no, y nadie entiende por qué los resultados difieren.

**`CLAUDE.local.md` tiene una trampa.** Claude Code lo cuenta como fichero de instrucciones. En un repositorio que solo tiene `AGENTS.md`, crearlo hace que tu Claude Code deje de leer `AGENTS.md`. Es otro motivo para tener siempre el `CLAUDE.md` con la importación: con él, tus notas locales se suman en lugar de sustituir.

**`AGENTS.override.md` es solo de Codex.** Sustituye al `AGENTS.md` de su mismo directorio y Claude Code lo ignora. No lo versiones: un fichero que cambia las reglas para una sola herramienta es justo la divergencia que este capítulo intenta evitar. Sirve para probar en local una variante de las instrucciones sin tocar el fichero del equipo.

Las plantillas `CLAUDE.personal.md` y `CLAUDE.local.md` de este producto son un punto de partida para los dos ficheros no versionados.

## Reglas por rutas

Claude Code permite sacar reglas a ficheros sueltos en `.claude/rules/` y limitar cada uno a unas rutas:

```markdown
---
paths:
  - "**/*.test.ts"
  - "**/*.test.tsx"
---

# Tests

- Busca los elementos por rol o por etiqueta, no por clase CSS.
- No uses esperas fijas: espera a la condición.
```

El frontmatter va al principio del fichero, como en el ejemplo. La regla se carga cuando Claude lee, escribe o edita un fichero que coincide con algún patrón, y mientras tanto no ocupa contexto. Los patrones son relativos al directorio que contiene `.claude/` y admiten `**` y llaves, como `src/**/*.{ts,tsx}`. Un fichero de reglas sin `paths` se carga siempre, igual que si su texto estuviera en `CLAUDE.md`.

La ventaja es clara: reglas que solo importan al tocar tests no gastan sitio cuando el agente está en otra cosa. El inconveniente también: solo las lee Claude Code. Para Codex y para el resto, ese texto no existe.

De ahí sale el criterio para elegir:

| Situación | Usa |
|---|---|
| Las reglas valen para una carpeta y todo lo que cuelga de ella | `AGENTS.md` anidado en esa carpeta |
| Las reglas valen para un tipo de fichero repartido por todo el árbol (tests junto al código, migraciones en varios módulos) | Regla por rutas, sabiendo que es solo para Claude Code |
| La regla protege de un daño serio | La raíz de `AGENTS.md`, siempre |

Empieza por los anidados, que cruzan herramientas. Recurre a las reglas por rutas cuando el patrón sea por tipo de fichero y no por carpeta. Y si una regla por rutas es importante también para quien usa Codex, déjala además, resumida en una línea, en el `AGENTS.md` de la raíz.

En `plantillas/reglas-claude/` tienes tres ejemplos listos para copiar a `.claude/rules/`.

## Ficheros anidados

Un `AGENTS.md` dentro de una carpeta contiene lo que solo vale allí: los comandos de esa parte, sus convenciones, sus límites. No repite nada de la raíz. Las plantillas de `plantillas/anidadas/` cubren los cuatro casos más habituales: tests, migraciones, frontend y documentación.

Para que funcionen en las dos herramientas hay que tener en cuenta cómo carga cada una (capítulo 1):

- **Codex** une los ficheros desde la raíz hasta el directorio donde lo lanzas, y no lee por debajo. Si arrancas en la raíz y el agente edita `apps/api/`, el `AGENTS.md` de `apps/api/` no está en su contexto. Hay dos remedios: lanzar Codex en la carpeta en la que vas a trabajar, o añadir en la raíz una línea que diga «antes de editar dentro de una carpeta, lee su `AGENTS.md` si existe». La plantilla de monorepo incluye esa línea.
- **Claude Code** carga bajo demanda los `CLAUDE.md` de subdirectorios cuando lee ficheros allí. Para que eso alcance a tu `AGENTS.md` anidado, pon a su lado un `CLAUDE.md` de una línea con la importación. La ruta de una importación se resuelve desde el fichero que la contiene, así que `apps/api/CLAUDE.md` con `@AGENTS.md` importa `apps/api/AGENTS.md`.

Si Claude Code lee por sí solo un `AGENTS.md` anidado cuando en la raíz ya hay un `CLAUDE.md` es algo que las fuentes de esta guía no aclaran. El `CLAUDE.md` gemelo evita depender de la respuesta.

```text
tienda/
├── AGENTS.md            reglas de todo el repositorio
├── CLAUDE.md            @AGENTS.md
└── apps/
    └── api/
        ├── AGENTS.md    solo lo propio de la API
        └── CLAUDE.md    @AGENTS.md
```

## Monorepos

Un monorepo es el caso en que todo lo anterior deja de ser opcional. El reparto que funciona:

- **Raíz:** cómo se instala, cómo se lanza una tarea en un solo paquete, qué paquetes hay y qué depende de qué, las reglas entre paquetes y los límites comunes. Nada de un paquete concreto.
- **Cada paquete con reglas propias:** su `AGENTS.md` con sus comandos, sus convenciones y sus límites, y su `CLAUDE.md` gemelo.
- **Paquetes sin reglas propias:** nada. Un fichero anidado vacío o con dos generalidades no ayuda.

Vigila el presupuesto de Codex, que es conjunto. Lo que cuenta es la suma de la cadena desde la raíz hasta el paquete más profundo en el que se trabaja:

```bash
cat AGENTS.md apps/api/AGENTS.md | wc -c
```

El resultado tiene que quedar por debajo de 32.768, y cuanto más lejos, mejor. Si la raíz ocupa veinte mil bytes, a los paquetes les quedan doce mil entre todos los niveles.

En Claude Code, si el monorepo es grande y los `CLAUDE.md` de otros equipos te estorban, el ajuste `claudeMdExcludes` de la configuración acepta una lista de patrones de ficheros que no se cargan:

```json
{
  "claudeMdExcludes": ["**/apps/facturacion/CLAUDE.md"]
}
```

Los patrones se comparan con rutas absolutas. El `CLAUDE.md` gestionado por la organización no se puede excluir.

## Migrar un repositorio que ya tiene uno de los dos

Si hoy tienes solo `CLAUDE.md`:

```bash
git mv CLAUDE.md AGENTS.md
printf '@AGENTS.md\n' > CLAUDE.md
```

Después, abre `AGENTS.md`, corta lo que sea específico de Claude Code y pégalo en `CLAUDE.md` debajo de la importación. Si en `AGENTS.md` quedan importaciones con `@`, sustitúyelas por una mención a la ruta: Codex no las resuelve.

Si hoy tienes los dos con contenido parecido: decide cuál está más al día, conviértelo en `AGENTS.md`, reduce el otro a la importación y revisa las diferencias una a una antes de borrar. El auditor detecta este caso cuando le pasas los dos ficheros a la vez y señala las líneas repetidas.

Si tienes ficheros de reglas de herramientas anteriores (`.cursorrules`, `.rules`, `.windsurfrules`), traslada lo que siga vigente a `AGENTS.md` y bórralos. Mientras existan, alguna herramienta los preferirá.
