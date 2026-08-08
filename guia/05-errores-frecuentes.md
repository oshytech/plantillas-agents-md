# 5. Errores frecuentes

Doce errores que se repiten en los ficheros de instrucciones. Cada uno trae el síntoma por el que lo reconocerás, la causa y la corrección con un antes y un después. Los ejemplos son ilustrativos: sustituye los nombres por los de tu proyecto.

En los bloques, las líneas que empiezan por `-` son el antes y las que empiezan por `+`, el después.

## 1. El fichero que lo cuenta todo

**Síntoma.** El agente cumple las reglas del principio y olvida las del final. En Codex, las reglas del fichero anidado no aparecen por ningún lado.

**Por qué ocurre.** El fichero ha crecido por acumulación hasta varios cientos de líneas. Supera el objetivo de 200 líneas de Claude Code y, en Codex, agota el presupuesto conjunto de 32 KiB, que corta sin avisar y deja fuera a los anidados.

**Corrección.** Recorta con las dos preguntas del capítulo 2. Lo que solo vale en una carpeta baja a un anidado; la documentación se sustituye por una referencia.

```diff
- ## Arquitectura
- (140 líneas que describen cada módulo, su historia y sus clases)
+ ## Mapa del repositorio
+ (12 líneas: qué hay en cada directorio y qué puede importar de qué)
+ Antes de crear un módulo nuevo, lee `docs/arquitectura.md`.
```

## 2. Frases que no dicen nada

**Síntoma.** El agente «cumple» la regla y el resultado no cambia. No sabrías decir si la ha seguido.

**Por qué ocurre.** La regla expresa un deseo y no una conducta: código limpio, buenas prácticas, cuidado con el rendimiento. Lo mismo pasa con la frase que asigna un papel al agente al principio del fichero.

**Corrección.** Sustituye cada una por la decisión concreta que tenías en la cabeza al escribirla. Si no había ninguna, bórrala.

```diff
- Eres un desarrollador experto. Escribe código limpio y sigue las buenas prácticas.
+ - Los servicios no importan nada de `src/api/`.
+ - Una función que supera los límites del linter se divide; no se desactiva la regla.
```

## 3. Comandos contados en prosa

**Síntoma.** El agente inventa un comando parecido al tuyo, lanza la suite completa tras cada cambio o termina sin ejecutar nada.

**Por qué ocurre.** Los comandos están dentro de un párrafo, incompletos, o falta el que más se usa: el de un solo test.

**Corrección.** Un bloque de código con un comando por línea, probados, incluido el de un test.

````diff
- Para probar usa pytest (o el script de tests) y acuérdate de pasar el linter antes.
+ ```bash
+ uv run pytest                                   # todos los tests
+ uv run pytest tests/test_orders.py::test_total  # un test
+ uv run ruff check .                             # lint
+ ```
````

## 4. Dos copias del mismo contenido

**Síntoma.** Claude Code y Codex se comportan de forma distinta en el mismo repositorio. Un comando está corregido en un fichero y no en el otro.

**Por qué ocurre.** `AGENTS.md` y `CLAUDE.md` se crearon copiando uno del otro y se han mantenido por separado.

**Corrección.** Una sola fuente. `CLAUDE.md` se reduce a la importación y a lo que sea solo de Claude Code.

```diff
- # Proyecto
- ## Comandos
- (las mismas 90 líneas que AGENTS.md, con dos diferencias que nadie decidió)
+ @AGENTS.md
+
+ ## Claude Code
+ - Para cambios en más de cinco ficheros, propón un plan antes de editar.
```

## 5. El fichero local que apaga AGENTS.md

**Síntoma.** A una persona del equipo, Claude Code le ignora todas las reglas del proyecto. Al resto le funciona.

**Por qué ocurre.** El repositorio solo tiene `AGENTS.md` y esa persona ha creado un `CLAUDE.local.md`. Claude Code lo cuenta como fichero de instrucciones y deja de leer `AGENTS.md`. Ocurre lo mismo si existe un `CLAUDE.md` sin la importación.

**Corrección.** Añade al repositorio un `CLAUDE.md` que importe `AGENTS.md`. A partir de ahí los ficheros locales se suman.

```diff
- (no existe CLAUDE.md; cada persona depende de no crear ficheros locales)
+ @AGENTS.md
```

## 6. Todo es importante

**Síntoma.** El fichero está lleno de mayúsculas y signos de exclamación, y las reglas marcadas se cumplen igual que las demás.

**Por qué ocurre.** Cada vez que una regla se incumplió, alguien le subió el volumen en lugar de reescribirla. Cuando todo grita, el énfasis deja de distinguir.

**Corrección.** Texto normal para todo, con el motivo cuando ayude. Deja el énfasis para una o dos reglas de daño irreversible.

```diff
- IMPORTANTE: NUNCA modifiques las migraciones!!! SIEMPRE crea una nueva!!!
+ - Las migraciones aplicadas no se editan: los entornos ya las han ejecutado.
+   Un cambio de esquema es un fichero nuevo en `migrations/`.
```

## 7. Prohibiciones sin salida

**Síntoma.** El agente deja de hacer lo prohibido y lo sustituye por algo igual de malo, o se queda bloqueado y pregunta.

**Por qué ocurre.** La regla dice qué no hacer y calla qué hacer. El agente tiene que adivinar la alternativa.

**Corrección.** Empieza por lo que sí se hace y deja la prohibición como aclaración.

```diff
- No uses fetch directamente.
+ - Las llamadas HTTP usan el cliente de `src/lib/api.ts`, que añade la sesión
+   y trata los errores. No llames a `fetch` desde un componente.
```

## 8. Pedir con palabras lo que hace una herramienta

**Síntoma.** Veinte líneas sobre sangrado, comillas y orden de imports, y aun así llegan cambios mal formateados.

**Por qué ocurre.** Se describe en prosa un resultado que un programa produce de forma exacta. El texto gasta espacio y no garantiza nada.

**Corrección.** Borra las reglas de estilo y deja el comando. Si la herramienta no existe todavía, configurarla rinde más que redactar.

```diff
- Usa dos espacios, comillas simples, punto y coma al final, imports ordenados
- alfabéticamente con los de terceros primero…
+ El formato lo aplica Prettier: `pnpm format`. No lo corrijas a mano.
```

## 9. Instrucciones caducadas

**Síntoma.** El agente ejecuta un comando que falla y dedica varios turnos a «arreglar» el entorno, o crea ficheros en un directorio que ya no se usa.

**Por qué ocurre.** El proyecto cambió y el fichero no. El agente no tiene forma de saber que el dato es viejo: para él, el fichero manda.

**Corrección.** Actualiza el fichero en la misma pull request que cambia el comando o la ruta, y pasa el auditor con la comprobación de rutas en la integración continua.

```diff
- npm run test:unit            (el script se renombró hace meses)
- Los modelos están en `app/models/`.
+ pnpm test
+ Los modelos están en `src/domain/`.
```

## 10. La regla crítica, en un fichero que no se carga

**Síntoma.** El agente toca justo lo que no debía, y la regla que lo prohibía existe.

**Por qué ocurre.** Está en un fichero anidado o en una regla por rutas. Codex, lanzado desde la raíz, no lee los ficheros de las subcarpetas; las reglas por rutas solo las lee Claude Code.

**Corrección.** Los límites que protegen de un daño serio van en el `AGENTS.md` de la raíz. Los anidados afinan, no protegen.

```diff
- (en db/AGENTS.md) No ejecutes migraciones contra bases de datos compartidas.
+ (en AGENTS.md, sección Límites) No ejecutes migraciones contra ninguna base de
+ datos que no sea la local. Las reglas de cómo escribirlas están en `db/AGENTS.md`.
```

## 11. Secretos y rutas de tu máquina

**Síntoma.** Un token aparece en el historial de git, o el agente de una compañera busca un directorio que solo existe en tu portátil.

**Por qué ocurre.** Se escribió el fichero pensando en la sesión propia. Pero se versiona, y su contenido viaja al proveedor del modelo en cada sesión de cada persona.

**Corrección.** Nombres de variables en lugar de valores, y rutas relativas a la raíz del repositorio. Lo que es solo tuyo va en `CLAUDE.local.md`.

```diff
- Usa la clave de pruebas sk_test_… y lanza el script de mi carpeta de proyectos.
+ La clave de pruebas se lee de la variable `PAYMENTS_TEST_KEY` (ver `.env.example`).
+ El script está en `scripts/seed.sh`.
```

## 12. Importar para «ahorrar» contexto

**Síntoma.** El `CLAUDE.md` es corto y ordenado, lleno de importaciones, y el agente sigue ignorando reglas. O las importaciones están en `AGENTS.md` y Codex nunca ve su contenido.

**Por qué ocurre.** En Claude Code, un fichero importado se carga entero junto al que lo importa: repartir el texto no lo reduce. En Codex no hay importaciones, así que `@docs/reglas.md` es una línea de texto sin efecto.

**Corrección.** Recorta en lugar de repartir. Lo que sea material de consulta se menciona como ruta para que el agente lo lea cuando lo necesite.

```diff
- @docs/arquitectura.md
- @docs/guia-de-estilo.md
- @docs/api.md
+ - Antes de cambiar un endpoint, lee `docs/api.md`.
+ - Antes de crear un módulo, lee `docs/arquitectura.md`.
```

## Cómo usar esta lista

Ante un fallo del agente, busca primero aquí el síntoma. Si la causa es una de estas doce, no hace falta una regla nueva, sino arreglar una que ya está. El auditor detecta de forma automática una parte de estos errores. El 2, el 3, el 6 y el 11, siempre. El 1, cuando el fichero supera los límites de tamaño. El 4 y la variante del 5 en la que `CLAUDE.md` no importa, cuando le pasas a la vez el `AGENTS.md` y el `CLAUDE.md` del mismo directorio. El 9, en lo que toca a rutas que ya no existen, cuando le indicas la raíz del repositorio con `--raiz`. El 12, cuando la importación está escrita en un `AGENTS.md`.

Los otros tres (prohibiciones sin salida, reglas que debería imponer una herramienta y reglas críticas mal situadas) exigen leer el fichero con criterio, y para eso está la lista de comprobación.
