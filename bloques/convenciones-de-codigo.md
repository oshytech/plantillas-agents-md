<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: convenciones de código

## Cuándo incluirla

Cuando el proyecto ha tomado decisiones que no se ven leyendo un par de ficheros o que contradicen lo habitual en su ecosistema, y cuando el agente ya ha cometido el mismo error dos veces.

No la incluyas para repetir lo que hace el formateador o el linter. La variante breve es el punto de partida para un proyecto nuevo; la detallada, para uno con historia y errores conocidos.

## Variante breve

````markdown
## Convenciones

- <decision-del-proyecto-que-contradice-lo-habitual>
- <error-que-el-agente-ya-ha-cometido-y-la-forma-correcta>
- Sigue el estilo del fichero que tocas. El formato lo aplica <herramienta-de-formato>.
- Antes de crear una utilidad, busca si ya existe en `<directorio-de-utilidades>`.
````

## Variante detallada

````markdown
## Convenciones

Nombres:

- <regla-de-nombres-para-ficheros>
- <regla-de-nombres-para-tipos-y-funciones-que-no-impone-el-linter>

Errores:

- <como-se-lanzan-y-donde-se-traducen-los-errores>
- No captures un error para registrarlo y seguir. O lo resuelves o lo dejas subir.

Datos:

- <como-se-accede-a-la-base-de-datos-y-donde>
- <formato-de-fechas-importes-e-identificadores>

Librerías:

- Para <tarea-habitual> se usa `<libreria-o-modulo-interno>`, no <alternativa-habitual>.
- <otra-eleccion-de-libreria-que-el-agente-no-adivinaria>

General:

- Sigue el estilo del fichero que tocas, también cuando no coincida con estas reglas. No mezcles un cambio de estilo con un cambio de lógica.
- No dejes código comentado ni comentarios que repiten lo que dice el código. Un comentario explica por qué.
- El formato lo aplica <herramienta-de-formato>. No lo corrijas a mano.
````

## Al adaptarla

- Cada línea tiene que pasar la prueba: si la borro, ¿el agente haría algo distinto y peor?
- Toda prohibición lleva su alternativa en la misma línea.
- Si una regla la puede comprobar el linter, configúralo y borra la línea.
