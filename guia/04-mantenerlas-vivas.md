# 4. Mantenerlas vivas

Un fichero de instrucciones empieza a caducar el día que lo terminas. Los comandos cambian, los directorios se mueven, el equipo toma decisiones nuevas. Y unas instrucciones equivocadas son peores que no tener ninguna: sin instrucciones el agente investiga; con instrucciones falsas, obedece.

Este capítulo trata el fichero como lo que es, una parte del repositorio que se mantiene con las mismas herramientas que el código: cambios pequeños, motivados y revisados.

## Cuándo añadir una regla

Después de un fallo repetido, no antes.

Escribir reglas por adelantado es tentador porque parece prudente. El resultado es un fichero lleno de advertencias sobre problemas que nunca han ocurrido, redactadas sin saber qué forma tendría el problema. Una regla escrita después de un fallo real es mejor en todo: sabes qué hizo mal el agente, en qué contexto, y puedes comprobar si la regla lo arregla.

El ciclo es este:

1. El agente hace algo mal. La primera vez, corrígelo en la conversación y sigue.
2. Lo hace mal otra vez, en otra sesión. Ahora es un patrón.
3. Antes de escribir nada, pregúntate dónde debe vivir el remedio (la sección siguiente).
4. Si el remedio es una línea en `AGENTS.md`, redáctala con el caso delante: qué hizo, qué debía hacer, dónde.
5. Compruébala: sesión nueva, la misma tarea u otra parecida. Si el agente repite el error, la regla está mal escrita o no se está cargando.

La excepción son los daños que no admiten una primera vez. «No ejecutes nada contra producción» se escribe el primer día. Son pocos y los conoces de antemano; están en la sección de límites.

## Dónde debe vivir el remedio

Una frase en `AGENTS.md` es el remedio más barato de escribir y el menos fiable de todos. Antes de recurrir a ella, recorre estas preguntas en orden y quédate con la primera que se conteste con un sí.

| Pregunta | Si la respuesta es sí | Por qué |
|---|---|---|
| ¿Puede comprobarlo un programa? | Linter, formateador, comprobación de tipos o un test | Se ejecuta siempre, con agente o sin él, y falla con un mensaje concreto |
| ¿Hay que impedir una acción del agente, o lanzar algo cada vez que hace otra? | Un hook o una regla de permisos de la herramienta | Lo ejecuta la herramienta, no el modelo: no depende de que se acuerde |
| ¿Es un procedimiento de varios pasos que se usa de vez en cuando? | Una skill | Se carga solo cuando hace falta, en lugar de ocupar sitio en todas las sesiones |
| ¿Solo importa en una parte del repositorio? | `AGENTS.md` anidado o regla por rutas | No gasta contexto cuando el agente está en otra zona |
| ¿Solo vale para la tarea de hoy? | La petición | No es una regla del proyecto |
| Nada de lo anterior | Una línea en `AGENTS.md` | |

Algunos ejemplos de cómo cambia la decisión:

- «Los imports van ordenados.» Lo comprueba un programa. Configura el linter y añade su comando a la sección de comandos. La frase sobra.
- «El dominio no importa de infraestructura.» También lo comprueba un programa: un test de arquitectura o una regla de imports del linter. Mientras no exista, la línea en `AGENTS.md` es un apaño aceptable; cuando exista, bórrala.
- «No edites `.env`.» Es impedir una acción. Una regla de permisos que deniegue la lectura y la edición de ese fichero lo garantiza. La línea en `AGENTS.md` puede quedarse como explicación, pero la protección es la regla de permisos.
- «Para publicar una versión: actualiza el changelog, crea la etiqueta, lanza el workflow y comprueba el despliegue.» Es un procedimiento ocasional de varios pasos. Es una skill; en `AGENTS.md` basta una línea que diga que existe.
- «Las fechas de la API van en UTC.» No lo comprueba ningún programa de forma sencilla, vale para todo el código y es una frase. Va en `AGENTS.md`.

Las skills viven en `.claude/skills/` para Claude Code y en `.agents/skills/` para Codex, cada una en su carpeta con un `SKILL.md`. Los hooks y las reglas de permisos se configuran en los ficheros de ajustes de cada herramienta. Sus formatos quedan fuera de esta guía; consulta la documentación oficial de la herramienta que uses.

El criterio de fondo: cuanto más caro sea el fallo, más abajo en esa tabla es un error dejarlo. Lo que no puede fallar nunca no se confía a una frase.

## Cuándo quitar una regla

Quitar cuesta más que añadir, porque nadie se atreve a borrar algo que quizá servía. Estas son las señales de que una línea ha cumplido:

- **Una herramienta ya lo impone.** Añadiste el linter o el test. La frase duplica y, cuando la configuración cambie, mentirá.
- **Lo que describe ya no existe.** El directorio se movió, el comando se renombró, la librería se sustituyó.
- **Nadie recuerda por qué está.** Mira en el historial de git quién la añadió y con qué mensaje. Si no hay motivo recuperable, bórrala y observa.
- **El agente ya no comete ese error sin ella.** Los modelos cambian. Para saberlo, quítala en una rama, repite un par de tareas que la ejercitaban y mira el resultado.
- **Dice lo mismo que otra.** Dos reglas que se solapan acaban contradiciéndose en el siguiente cambio.

Borrar una regla es reversible: está en el historial. Si el fallo reaparece, vuelves a añadirla, esta vez sabiendo que hace falta.

Un patrón que conviene cortar pronto es el fichero convertido en diario de incidentes: cuarenta líneas que empiezan por «no hagas», una por cada susto. Cuando veas tres prohibiciones sobre el mismo tema, sustitúyelas por la regla positiva que las resume. «No uses `any`», «no uses `as`» y «no uses `@ts-ignore`» son una sola regla sobre cómo se trata lo que el compilador no puede verificar.

## Cómo comprobar que una regla se cumple

Hay dos comprobaciones distintas y conviene no confundirlas.

**Que la regla llega al modelo.** Es la que más se da por supuesta y la que más falla, por los motivos del capítulo 1: fichero cortado por tamaño, anidado que no se carga desde el directorio de arranque, `CLAUDE.md` que no importa `AGENTS.md`.

- En Codex 0.169.0 puedes ver la entrada completa del modelo sin gastar una llamada:

```bash
codex debug prompt-input "hola"
```

- En cualquier herramienta, abre una sesión nueva y pregunta algo cuya respuesta solo esté en el fichero: «¿qué comando usas para lanzar un solo test en este repositorio?». Si contesta con el tuyo, el fichero ha llegado. Esto no prueba que vaya a obedecer, solo que lo ha leído.

**Que el agente la sigue.** Aquí la única prueba válida es una tarea.

1. Elige una tarea pequeña y real que obligue a aplicar la regla.
2. Lánzala en una sesión nueva, sin mencionar la regla en la petición.
3. Mira el diff y los comandos que ha ejecutado.
4. Si no la ha cumplido, reescribe la regla (más concreta, con ejemplo, más arriba en el fichero) y repite. Si tras dos reescrituras sigue sin cumplirse, deja de insistir con texto y vuelve a la tabla de la sección anterior.

Una regla que has redactado de forma comprobable, como pide el capítulo 2, se verifica mirando el resultado. Una que no se puede verificar tampoco se puede mantener: no sabrás si sirve.

## El fichero se revisa como código

- **Cada cambio de instrucciones va en un commit propio**, con un mensaje que dice qué fallo lo motiva. El motivo vive en el historial, no en el fichero: el agente no necesita saber por qué se añadió una regla, y tú sí cuando dudes si quitarla.
- **Pasa por revisión.** Una línea nueva en `AGENTS.md` cambia el comportamiento del agente para todo el equipo. Merece que la lea alguien más.
- **Quien cambia un comando, cambia el fichero.** Si una pull request renombra un script, mueve un directorio o sustituye una librería, el `AGENTS.md` se actualiza en esa misma pull request. Añádelo a tu plantilla de pull request si la tienes.
- **El auditor en la integración continua** detecta la parte mecánica: tamaño, rutas que ya no existen, marcadores sin rellenar, secretos.

```bash
python3 herramientas/auditar-instrucciones.py --minimo 80 --raiz . AGENTS.md CLAUDE.md
```

El comando devuelve un código de salida distinto de cero si algún fichero queda por debajo de la nota mínima, así que sirve tal cual como paso de un pipeline. Ajusta la ruta al sitio donde hayas copiado el script. Si tu repositorio es público, no lo copies dentro: la licencia solo permite guardarlo en repositorios privados.

## La revisión periódica

Aunque nadie toque el fichero, el repositorio cambia a su alrededor. Reserva media hora cada cierto tiempo (una vez al mes en un proyecto activo es razonable) y siempre que ocurra alguno de estos hechos:

- Cambia la herramienta de build, el gestor de paquetes o el framework de tests.
- Sube una versión mayor del framework principal.
- Se reorganizan directorios.
- El equipo adopta una herramienta de agentes nueva o actualiza la que tiene a una versión mayor.
- El agente empieza a fallar en algo que antes hacía bien.

La revisión tiene cinco pasos:

1. Ejecuta todos los comandos del fichero, uno a uno, en una copia limpia del repositorio.
2. Pasa el auditor con la opción que comprueba las rutas citadas.
3. Lee cada línea con la pregunta del capítulo 2: si la borro, ¿el agente haría algo distinto y peor?
4. Mide el tamaño, incluida la cadena de ficheros anidados más larga.
5. Repasa la conversación de las últimas sesiones en las que tuviste que corregir al agente y decide si algo merece regla.

La lista de comprobación que acompaña a esta guía sirve de guion para esa media hora.

## Los ficheros generados

Las herramientas ofrecen generar el fichero por ti; en Codex, por ejemplo, `/init` escribe un `AGENTS.md` de partida en el directorio actual. Como punto de arranque ahorra teclear los comandos. Pero un fichero generado describe sobre todo lo que la herramienta ha podido leer en el código, que es justo lo que no hace falta decir: el criterio del capítulo 2 lo dejaría en un tercio.

Si partes de un fichero generado, trátalo como un borrador ajeno: comprueba cada comando, borra las descripciones de lo evidente y añade lo que ninguna herramienta puede saber, que son los límites y las decisiones del equipo.

## Qué queda fijo y qué se mueve

Para cerrar, una forma de pensar en el fichero que ayuda a mantenerlo. Tiene dos partes con ritmos distintos:

- **La parte estable:** comandos, mapa y límites. Cambia cuando cambia el proyecto, y cambia en la misma pull request.
- **La parte viva:** convenciones y reglas de pruebas. Crece con los fallos repetidos y mengua cuando una herramienta asume la regla o el fallo deja de ocurrir.

Si la parte viva solo crece, el proceso está cojo: falta la mitad que borra. Un fichero sano tiene, a lo largo de un año, un tamaño parecido al del principio y un contenido bastante distinto.
