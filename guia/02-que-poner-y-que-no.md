# 2. Qué poner y qué no

El capítulo anterior deja una restricción: el espacio es poco y se comparte. Este da el criterio para repartirlo. No es una lista de secciones que copiar, sino una pregunta que se le hace a cada línea antes de dejarla entrar.

## El criterio: dos preguntas por línea

Una línea merece estar en tu `AGENTS.md` si la respuesta a estas dos preguntas es sí:

1. ¿El agente no puede deducirlo leyendo el código en un tiempo razonable?
2. ¿Si lo hace mal, cuesta caro?

Las dos a la vez. Lo que se deduce del código no hace falta decirlo, porque el agente lee código más rápido que tú. Y lo que no se deduce pero da igual tampoco: si el agente nombra una variable local de una forma u otra, nadie pierde una tarde.

| Ejemplo | ¿Se deduce del código? | ¿Sale caro fallar? | ¿Entra? |
|---|---|---|---|
| «El proyecto usa TypeScript» | Sí, hay un `tsconfig.json` | No | No |
| «Los tests se lanzan con `pnpm vitest run <fichero>`» | A medias: hay que leer `package.json` y probar | Sí: sin eso lanza la suite entera o inventa el comando | Sí |
| «No edites `src/generated/`, se regenera con `pnpm codegen`» | No: parece código normal | Sí: el cambio se pierde en el siguiente build | Sí |
| «Usa nombres de variable descriptivos» | No aplica | No | No |
| «Los importes son enteros en céntimos, nunca decimales» | Solo si lee el módulo adecuado | Sí: errores de redondeo en facturas | Sí |
| «Las migraciones aplicadas no se editan» | No: son ficheros SQL como cualquier otro | Sí: entornos desincronizados | Sí |
| «La arquitectura sigue el patrón hexagonal porque en su día…» | No | No: la historia no cambia lo que hay que hacer | No |

Hay una forma rápida de aplicar el criterio a un fichero que ya existe. Recorre cada línea y pregúntate: si la borro, ¿el agente haría algo distinto y peor? Si la respuesta es «no» o «no lo sé», bórrala. Las que dudas se recuperan cuando el agente falle, que es el momento en que sabrás cómo redactarlas (capítulo 4).

## Por qué recortar no es una cuestión de gusto

Cada línea que añades tiene dos costes. El primero es de espacio: resta del presupuesto de 32 KiB que Codex reparte entre todos los ficheros de proyecto y acerca tu fichero al objetivo de 200 líneas que da Claude Code. El segundo es de atención: la documentación de Claude Code dice de forma expresa que más líneas reducen el seguimiento de las instrucciones. Una regla importante rodeada de veinte obvias tiene menos probabilidades de cumplirse que la misma regla sola.

Por eso la pregunta no es «¿esto es verdad?» ni «¿esto es útil?». Casi todo lo que la gente escribe en estos ficheros es verdad y algo útil. La pregunta es si es más útil que lo que desplaza.

Mi recomendación para el fichero raíz: entre 80 y 150 líneas. No es un límite documentado, es el tamaño en el que caben las secciones que funcionan sin relleno, y deja margen dentro del objetivo de Claude Code y del presupuesto de Codex para los ficheros anidados. Las plantillas de stack de este producto están en ese rango por la misma razón.

## Las secciones que funcionan

Estas son, por orden de valor. Si solo tienes veinte minutos, escribe las tres primeras.

### Comandos

Es la sección que más rinde, porque el agente ejecuta. Un comando exacto le ahorra leer el `package.json`, el `Makefile` y el CI para adivinarlo, y te ahorra a ti que adivine mal.

- Van en un bloque de código, uno por línea, con un comentario corto. Un comando dentro de un párrafo se pierde y no se puede copiar entero.
- Incluye siempre el de un solo test. Sin él, el agente lanza la suite completa después de cada cambio o no lanza nada.
- Incluye los de comprobación: lint, tipos, formato y build. Son los que definen cuándo ha terminado.
- Escribe solo comandos que hayas ejecutado. Un comando que falla es peor que ninguno: el agente pierde turnos intentando arreglar el entorno.

### Mapa del repositorio

No es la salida de `tree`. El agente puede listar directorios; lo que no sabe es qué significa cada uno ni dónde va lo nuevo. Un buen mapa responde a «¿dónde pongo esto?» y a «¿qué puede importar de qué?».

- Diez o quince líneas, con una frase por entrada.
- Marca lo que no se edita: generado, de terceros, salida del build.
- Añade la regla de dependencias entre capas en una frase. Es lo que el código no dice y lo que más se rompe.

### Límites

Qué no se toca y qué exige preguntar antes. Es la sección que evita los daños caros, y casi nunca se deduce del código: un fichero de migración aplicada y uno pendiente tienen el mismo aspecto.

Sepárala en dos listas, «no toques» y «pregunta antes de», porque piden conductas distintas. La primera es una prohibición. La segunda deja la puerta abierta y le dice al agente que pare y consulte, que es lo que quieres cuando el cambio puede ser legítimo.

### Convenciones

Aquí es donde más relleno se acumula. Aplica el criterio con dureza: solo lo que el linter no impone y lo que el modelo, por costumbre, haría de otra manera. Dos fuentes fiables:

- Decisiones del proyecto que contradicen lo habitual en el ecosistema: «las dependencias se declaran con `Annotated`», «las entidades no son `data class`».
- Errores que el agente ya ha cometido en tu repositorio. Son las líneas con mejor justificación de todo el fichero.

Lo que el formateador arregla solo no es una convención que haya que escribir. Es un comando en la sección de comandos.

### Pruebas

Qué tipo de test se espera, dónde va, con qué se simula lo externo y qué no vale. La regla que más protege es la que impide el atajo: no borrar ni debilitar un test para que pase.

### Definición de terminado

Una lista corta de condiciones comprobables: qué comandos tienen que pasar y qué tiene que contar el agente al acabar. Sin ella, «terminado» significa «el código compila» y te toca a ti descubrir el resto.

### Git

Solo si tu flujo tiene reglas propias: formato de commits, nombres de rama, si puede o no hacer `push`. Tres líneas.

## Cómo se redacta una instrucción que se cumple

Una instrucción se cumple cuando el agente puede saber, sin interpretarla, si la está cumpliendo. Eso pide tres propiedades.

**Concreta.** Nombra el fichero, la función, la librería. «Valida la entrada» obliga a decidir dónde y con qué; «valida la entrada en la ruta con los esquemas de `src/schemas/`» no.

**Comprobable.** Alguien, tú o un script, tiene que poder mirar el resultado y decir si se cumplió. «Escribe tests suficientes» no se puede comprobar. «Cada endpoint nuevo tiene un test de entrada inválida y otro de falta de permisos» sí.

**Con el comando o el ejemplo.** Si la regla se verifica con un comando, ponlo. Si se entiende mejor con un caso, ponlo: un ejemplo de una línea del propio repositorio vale más que un párrafo de descripción.

| En lugar de | Escribe |
|---|---|
| Maneja bien los errores | Los servicios lanzan los errores de `src/shared/errors.ts`; solo el manejador central los convierte en respuesta HTTP |
| Ten cuidado con la base de datos | No edites migraciones ya aplicadas. Un cambio de esquema es un fichero nuevo en `migrations/` |
| Asegúrate de que todo funciona | Antes de terminar, `pnpm typecheck` y `pnpm test` pasan sin errores |
| Sigue el estilo del proyecto | Copia la estructura de `src/modules/orders/` para un módulo nuevo |
| No uses librerías raras | Pregunta antes de añadir una dependencia; di cuál y para qué |

Cuatro hábitos de redacción que ayudan:

- **Toda prohibición lleva su alternativa.** «No uses `session.query()`» deja al agente sin saber qué usar. «Usa `select()` con `session.execute()`; no `session.query()`» resuelve la duda.
- **El motivo, cuando no es evidente, en media frase.** «Las entidades no son `data class`: el `equals` generado falla con proxies perezosos». El motivo permite aplicar la regla a casos que no previste.
- **Una regla por viñeta.** Si una viñeta tiene tres frases con tres obligaciones, la tercera se cumple menos.
- **Apunta en lugar de copiar.** «Antes de tocar pagos, lee `docs/pagos.md`» cuesta una línea y el agente lee el documento solo cuando lo necesita. Escríbelo como ruta entre comillas invertidas, no como importación con `@`: una importación en `CLAUDE.md` carga el documento entero en todas las sesiones.

Sobre el énfasis: las mayúsculas y los «IMPORTANTE» funcionan mientras son la excepción. Un fichero con diez avisos en mayúsculas no tiene ninguno. Reserva el énfasis para una o dos reglas cuyo incumplimiento sea irreversible y deja el resto en texto normal.

Sobre el idioma: escribe la prosa en el idioma en el que el equipo revisa el código, porque unas instrucciones que nadie relee caducan. Los comandos, los identificadores y los ejemplos de commit van tal cual se escriben en el proyecto.

## Qué sobra

Si tu fichero supera las 150 líneas, casi seguro que contiene algo de esta lista.

- **Lo que impone una herramienta.** Sangrado, comillas, orden de imports, longitud de línea. Si el formateador lo arregla, la instrucción es «ejecuta el formateador».
- **Lo que ya está en el README.** La descripción comercial del proyecto, cómo contribuir, la historia. Dos líneas de contexto bastan.
- **Consejos genéricos.** «Código limpio», «buenas prácticas», «principios SOLID». El modelo ya los conoce y no le dicen nada sobre tu proyecto.
- **El rol.** «Eres un ingeniero sénior experto en…». No aporta información sobre el repositorio.
- **Listas de versiones y dependencias.** Están en el fichero de dependencias y ahí no caducan. Di la versión solo cuando condiciona cómo se escribe el código.
- **Documentación de API o de arquitectura pegada entera.** Apunta al documento.
- **Instrucciones de una tarea concreta.** Lo que solo vale para el cambio de esta semana va en la petición, no en el fichero.
- **Preferencias personales.** El idioma en que quieres las respuestas o tu editor van en tu fichero de usuario, no en el del equipo (capítulo 3).
- **Secretos y rutas de tu máquina.** Nunca. El fichero se versiona y viaja a cada sesión.
- **Explicaciones de por qué el código es como es.** Interesan a una persona que llega nueva; al agente le basta con qué hacer.

## El procedimiento, en orden

1. Parte de la plantilla de tu stack o, si no la hay, de la mínima.
2. Rellena los comandos y ejecútalos uno a uno.
3. Escribe el mapa pensando en «dónde va lo nuevo» y la regla de dependencias.
4. Escribe los límites con el equipo delante: son conocimiento que no está en ningún fichero.
5. De las convenciones de la plantilla, borra las que tu proyecto no sigue y añade las dos o tres decisiones propias que contradicen lo habitual.
6. Pasa cada línea por las dos preguntas del principio.
7. Pasa el auditor y corrige lo que señale.
8. Úsalo una semana antes de añadir nada más. Lo que falte aparecerá en forma de errores concretos, y esos se redactan solos.
