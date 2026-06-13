<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: comunicación

## Cuándo incluirla

Cuando las respuestas del agente no encajan con cómo trabajas: resúmenes largos, idioma equivocado, preguntas a destiempo o ninguna pregunta. En un fichero de equipo, incluye solo lo que el equipo comparte, como el idioma del código y de los commits.

Las preferencias de una sola persona no van en el fichero del repositorio. Van en su fichero personal: `~/.claude/CLAUDE.md` en Claude Code o el `AGENTS.md` del directorio de configuración de Codex. La variante breve es para el fichero de equipo; la detallada está pensada para repartirla entre los dos.

## Variante breve

````markdown
## Comunicación

- Código, nombres y comentarios en <idioma-del-codigo>. Commits y documentación en <idioma-de-la-documentacion>.
- Si la tarea admite dos lecturas con resultados distintos, pregunta antes de empezar.
- Al terminar, di qué has cambiado, qué has comprobado y qué no.
````

## Variante detallada

````markdown
## Comunicación

Idioma:

- Código, nombres y comentarios en <idioma-del-codigo>.
- Commits, pull requests y documentación en <idioma-de-la-documentacion>.
- Los mensajes que ve el usuario final, en <idioma-del-producto>, a través de <mecanismo-de-traducciones>.

Antes de empezar:

- Si la tarea admite dos lecturas con resultados distintos, pregunta. Una pregunta, con las opciones que ves.
- Si la tarea es clara, no preguntes: empieza.
- Para un cambio que toca más de <numero> ficheros o una decisión de diseño, propón el plan en pocas líneas antes de escribir código.

Mientras trabajas:

- Si descubres que el planteamiento no sirve, para y dilo. No sigas por un camino que ya sabes que hay que deshacer.
- Si algo del repositorio contradice estas instrucciones, dilo: lo más probable es que estas instrucciones estén desactualizadas.

Al terminar:

- Qué has cambiado, en una lista corta.
- Qué has comprobado y con qué resultado, incluidos los fallos.
- Qué no has hecho o no has podido verificar.
- Sin resumen de lo que ya se ve en el diff y sin valoraciones sobre la calidad del resultado.
````

## Al adaptarla

- No le pidas tono ni personalidad. No cambian el código y ocupan sitio.
- La instrucción de avisar cuando el repositorio contradice el fichero convierte al agente en una alarma de instrucciones caducadas.
- Si quieres respuestas más cortas, pídelo con un límite concreto de formato en lugar de con un adjetivo.
