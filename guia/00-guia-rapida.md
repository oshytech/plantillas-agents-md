# Guía rápida

Lo esencial para escribir un `AGENTS.md` y un `CLAUDE.md` que Claude Code y Codex lean y cumplan. Los datos de formato están comprobados a 7 de diciembre de 2026 contra la documentación oficial de las dos herramientas y, en el caso de Codex, contra la versión 0.169.0 de su línea de comandos.

## La idea: un solo texto

Las instrucciones del proyecto van en `AGENTS.md`. `CLAUDE.md` contiene una línea que lo importa y, debajo, lo que solo aplique a Claude Code:

```markdown
@AGENTS.md

## Claude Code

- <instruccion-que-solo-aplica-a-claude-code>
```

Con eso las dos herramientas leen lo mismo y tú mantienes un fichero. Dos ficheros con contenido parecido acaban contradiciéndose en cuanto alguien actualiza solo uno.

## Cómo llega el fichero al agente

Saber esto evita escribir para un lector que no existe.

Codex:

- Lee un fichero global de tu directorio de Codex y, después, los `AGENTS.md` que hay desde la raíz del proyecto hasta el directorio de trabajo. Los concatena empezando por la raíz.
- No sigue hacia abajo: un `AGENTS.md` de una carpeta más profunda que el directorio de trabajo no se carga.
- No tiene sintaxis de importación. Una línea como `@docs/reglas.md` es texto.
- Tiene un presupuesto de 32.768 bytes por defecto (`project_doc_max_bytes`). En la versión 0.169.0 ese presupuesto es uno para todos los ficheros de proyecto juntos, y lo que no cabe se corta sin avisar.

Claude Code:

- Lee `CLAUDE.md`. Carga al empezar los del directorio de trabajo y sus superiores, y los de subdirectorios cuando lee ficheros de allí.
- Resuelve las importaciones `@ruta`, con rutas relativas al fichero que importa. Importar no ahorra contexto: el fichero importado se carga entero.
- Desde la versión 2.1.277 lee `AGENTS.md` de forma nativa, pero solo si no hay ningún `CLAUDE.md` ni `CLAUDE.local.md`. Por eso conviene el `CLAUDE.md` con la importación: funciona igual aunque alguien del equipo cree después un fichero local.
- Su documentación recomienda menos de 200 líneas por `CLAUDE.md`.

En los dos casos, el fichero se carga entero en cada sesión. Cada línea compite por sitio con la tarea que le pides al agente.

## Qué poner

Seis secciones, en este orden:

1. **Comandos**, en un bloque de código y uno por línea: instalar, arrancar, tests, un solo test, lint, formato y build. Es la sección que más se usa.
2. **Mapa del repositorio**: qué hay en cada directorio, dónde va el código nuevo y qué puede importar de qué.
3. **Convenciones**: las decisiones del proyecto que no se ven leyendo un par de ficheros o que contradicen lo habitual en el stack.
4. **Pruebas**: qué test se espera de cada cambio y qué atajos no valen.
5. **Límites**, en dos listas separadas: lo que no se toca y lo que se pregunta antes de hacer.
6. **Terminado significa**: los comandos que tienen que pasar antes de dar la tarea por cerrada.

## Qué dejar fuera

- Lo que el agente ve leyendo el código: la lista de dependencias, el lenguaje, el nombre del framework.
- La historia del proyecto y la descripción del negocio que no cambia cómo se escribe el código.
- Las reglas que ya aplica una herramienta. Si el formateador pone las comillas, no lo escribas: pon el comando del formateador.
- Roles y adjetivos: «eres un ingeniero sénior», «código limpio», «buenas prácticas». No cambian nada de lo que hace el agente.
- Secretos, también los de desarrollo, y rutas absolutas de tu máquina.
- Documentación entera importada con `@`. Escribe cuándo hay que leerla: «Antes de cambiar un endpoint, lee `docs/api.md`».

## Cómo escribir cada línea

Aplica una prueba a cada línea: si la borro, ¿el agente haría algo distinto y peor? Si la respuesta es no, sobra.

Una regla sirve cuando se puede comprobar si un cambio la cumple:

```diff
- Maneja los errores adecuadamente.
+ Los servicios lanzan las excepciones de `src/errors.ts`. Solo el manejador global las convierte en respuesta HTTP.
```

Una prohibición sirve cuando dice qué hacer en su lugar:

```diff
- No uses `any`.
+ No uses `any`. Si no conoces el tipo, usa `unknown` y estréchalo con una comprobación.
```

El énfasis sirve cuando es escaso. Si diez líneas llevan «IMPORTANTE», ninguna destaca. Reserva las mayúsculas para una o dos reglas que protegen de un daño difícil de deshacer.

Los comandos van en bloque, no en una frase:

````markdown
## Comandos

```bash
npm ci
npm run dev
npm test
npm test -- src/orders/orders.service.test.ts   # un solo fichero
npm run lint
```
````

## Ficheros para subdirectorios

Cuando una parte del repositorio tiene reglas propias, como los tests o las migraciones, puedes poner allí un `AGENTS.md` con solo esas reglas. Codex lo suma cuando lo arrancas desde esa carpeta o desde una inferior. Para que Claude Code lo lea también, pon al lado un `CLAUDE.md` con la línea `@AGENTS.md`.

Dos precauciones:

- Las reglas que protegen de un daño serio van en el fichero raíz. Un fichero anidado solo se carga en algunas sesiones.
- No repitas en el anidado lo que ya dice la raíz. En Codex los dos comparten el mismo presupuesto de tamaño.

## Pasos para empezar

1. Copia `plantillas/base/AGENTS.minimo.md` a la raíz de tu repositorio con el nombre `AGENTS.md`, o la de tu stack si está en `plantillas/stacks/`. El instalador `herramientas/instalar-plantilla.sh` lo hace por ti.
2. Copia `plantillas/base/CLAUDE.md` al lado.
3. Sustituye cada marcador `<descripcion-en-minusculas>` por el dato real y borra el comentario inicial de los dos ficheros.
4. Ejecuta una vez cada comando que hayas escrito. Corrige los que fallen.
5. Abre una sesión nueva y pregunta al agente algo que solo pueda saber por el fichero, por ejemplo cómo se lanza un solo test.
6. Repasa la [lista de comprobación](lista-de-comprobacion.md) y pasa el auditor tal como explica el README.

## Mantenerlo

- Añade una regla cuando el agente cometa el mismo error por segunda vez, y escríbela a partir de ese caso.
- Actualiza el fichero en el mismo cambio que modifica un comando o mueve un directorio. Una instrucción caducada es peor que ninguna: el agente la sigue.
- Cuando el fichero crezca, relee entero y borra lo que ya no pase la prueba de la línea.
- Para comprobar que el fichero llega, abre una sesión nueva y pregunta algo que solo esté en él. En Codex 0.169.0, además, `codex debug prompt-input "hola"` imprime la entrada completa que recibe el modelo.
