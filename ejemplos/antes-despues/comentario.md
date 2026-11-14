# Antes y después, cambio a cambio

`AGENTS.antes.md` es un fichero verosímil con los defectos habituales. `AGENTS.despues.md` es el mismo proyecto con las instrucciones reescritas según la guía. Los dos son ejemplos ilustrativos: el proyecto, un gestor de reservas de salas, no existe.

Para ver la diferencia con el auditor, desde la carpeta del producto:

```bash
python3 herramientas/auditar-instrucciones.py ejemplos/antes-despues/AGENTS.antes.md ejemplos/antes-despues/AGENTS.despues.md
```

El primero saca 0 sobre 100 y el segundo, 100. La nota del primero se va así:

| Regla del auditor | Puntos que resta |
|---|---|
| `secretos` | 30 |
| `sin-comandos` | 20 |
| `secciones` | 20 |
| `frases-vagas` | 20 (el tope de la regla; hay nueve) |
| `enfasis` | 10 |
| `importacion-en-agents` | 10 |
| `rutas-locales` | 8 |
| `comando-en-linea` | 6 |
| `duplicadas` | 3 |
| `marcadores` | 3 |

Suman más de cien, así que la nota se queda en cero. Lo que sigue recorre los cambios en el orden en que aparecen en el fichero.

## 1. El rol y los adjetivos

**Antes.** «Eres un ingeniero de software sénior experto en Python y FastAPI. Tu misión es ayudar al equipo a escribir código limpio, mantenible y de alta calidad siguiendo siempre las buenas prácticas.»

**Qué falla.** Cuatro frases vagas en una línea y ningún dato sobre el repositorio. El agente no hace nada distinto por leerla.

**Después.** Dos líneas que dicen qué es el proyecto y sobre qué versiones corre. Es lo único de la introducción que condiciona cómo se escribe el código.

## 2. La historia y la lista de tecnologías

**Antes.** Un párrafo con el origen del proyecto, la migración desde otro framework y diez nombres de herramientas.

**Qué falla.** La historia no cambia lo que hay que hacer hoy. La lista de herramientas está en el fichero de dependencias, donde no caduca. «La arquitectura es por capas» no dice qué capas ni qué puede importar de qué.

**Después.** La historia desaparece. De las herramientas quedan las que aparecen en un comando o en una regla. La arquitectura pasa a ser el mapa del repositorio, con la regla que importa: los servicios no importan nada de FastAPI.

## 3. Las importaciones con arroba

**Antes.** Dos líneas, `@docs/arquitectura.md` y `@docs/api.md`.

**Qué falla.** En un `AGENTS.md` no hacen nada: Codex no resuelve importaciones y el agente solo ve dos líneas de texto. Si este contenido se copiara a un `CLAUDE.md`, pasaría lo contrario: Claude Code cargaría los dos documentos enteros en todas las sesiones.

**Después.** Una línea en la sección de límites: «Antes de cambiar un endpoint, lee `docs/api.md`. Antes de crear un módulo, lee `docs/arquitectura.md`». El agente abre el documento cuando la tarea lo pide.

## 4. Los comandos dentro de un párrafo

**Antes.** Tres comandos repartidos en dos frases, sin comando para un solo test, sin lint y con un «siempre que sea posible» que deja los tests como opcionales.

**Qué falla.** No se pueden copiar de un vistazo y falta el que más se usa. El auditor lo señala dos veces: no hay bloque de comandos y hay comandos citados en el texto que no están en ningún bloque.

**Después.** Un bloque con nueve comandos, uno por línea y con su comentario: dependencias, base de datos, migraciones, arranque, tests, un test, lint, formato y reinicio de la base de datos. La obligación de pasar los tests se convierte en una condición de terminado, sin «si es posible».

## 5. Los tres avisos en mayúsculas

**Antes.** «IMPORTANTE: NUNCA subas código sin tests!!!», «IMPORTANTE: SIEMPRE usa type hints.» y «MUY IMPORTANTE: NO TOQUES LA BASE DE DATOS DE PRODUCCIÓN.»

**Qué falla.** Siete marcas de énfasis en tres líneas. Las tres reglas tienen el mismo volumen aunque solo la tercera protege de un daño irreversible. Y ninguna dice cómo cumplirla: ¿qué tests?, ¿qué pasa con la base de datos local?

**Después.** Cada una va a su sección, en texto normal y con contenido comprobable:

- Tests: «Cada endpoint nuevo tiene tres casos: petición correcta, entrada inválida y usuario sin permiso».
- Tipos: «Las funciones públicas llevan anotaciones de tipo».
- Producción: «No ejecutes nada contra una base de datos que no sea la local». Está redactada sobre lo que sí se permite, que es más fácil de cumplir que una prohibición con excepciones implícitas.

## 6. La ruta de una máquina

**Antes.** Un script de reinicio en una ruta absoluta de Windows.

**Qué falla.** Esa ruta solo existe en el equipo de quien escribió el fichero. Para el resto del equipo, y para un agente en integración continua, es una instrucción imposible de cumplir.

**Después.** El script vive en el repositorio y se llama con una ruta relativa desde el bloque de comandos: `python scripts/reset_db.py`. Arreglar la instrucción ha exigido arreglar antes el proyecto, y es lo habitual: muchas líneas malas de un `AGENTS.md` tapan algo que falta en el repositorio.

## 7. La contraseña

**Antes.** Una URL de conexión con usuario y contraseña.

**Qué falla.** El fichero se versiona y su contenido viaja en cada sesión de cada persona. Que la contraseña sea de un entorno local no lo hace aceptable: las contraseñas se reutilizan y el patrón se copia.

**Después.** «La configuración se lee de variables de entorno. La lista está en `.env.example`; no leas ni escribas `.env`». Si el valor hubiera sido real, además habría que cambiarlo: borrarlo del fichero no lo borra del historial.

## 8. Las reglas de formato

**Antes.** Cuatro viñetas sobre espacios, longitud de línea, comillas y orden de imports.

**Qué falla.** Todo eso lo hace Ruff de forma exacta. Escrito en prosa ocupa sitio y no garantiza nada.

**Después.** Dos comandos en el bloque (`ruff check .` y `ruff format .`) y una línea en convenciones: «El formato lo aplica Ruff. No lo corrijas a mano».

## 9. Las reglas que no se pueden comprobar

**Antes.** «Maneja los errores adecuadamente», «Ten cuidado con el rendimiento de las consultas» y «Los endpoints deben devolver los códigos de estado correctos».

**Qué falla.** Ninguna permite decidir si un cambio la cumple.

**Después.** Dos de ellas tenían detrás una decisión real y se han escrito: los servicios lanzan las excepciones de `app/errors.py` y los manejadores las convierten en respuesta; `201` al crear y `204` al cancelar. La del rendimiento no tenía detrás ninguna regla concreta y se ha borrado. Si un día el agente escribe una consulta lenta, ese caso dirá cómo redactarla.

## 10. La línea repetida

**Antes.** «Maneja los errores adecuadamente» aparece dos veces en la misma lista.

**Qué falla.** Es la señal de un fichero que crece por acumulación y que nadie relee entero.

**Después.** Desaparece con el cambio anterior.

## 11. El pendiente y la ruta caducada

**Antes.** «TODO: documentar el despliegue» y «Los modelos están en `app/models.py`».

**Qué falla.** Un pendiente no es una instrucción. Y la ruta es de cuando los modelos eran un solo fichero; hoy son un paquete. El agente crearía ahí un fichero que nadie importa.

**Después.** El pendiente sale del fichero y va al gestor de tareas. La ruta se corrige en el mapa: `app/models/`. Este tipo de error lo detecta el auditor cuando se le indica la raíz del repositorio con la opción `--raiz`, porque comprueba que las rutas citadas existen.

## 12. Lo que no estaba

El fichero original no tenía mapa, ni límites, ni reglas de pruebas, ni definición de terminado. Tampoco decía nada de lo único que el agente no puede deducir y que sale caro: las reglas de negocio.

**Después.** Aparecen las dos que importan en este proyecto: una reserva no puede solaparse con otra de la misma sala, y esa comprobación vive en un único sitio; las horas se guardan en UTC. Son las líneas con más valor del fichero nuevo, y ningún auditor puede escribirlas por ti: salen de preguntarse qué error del agente te costaría más.

## El resultado

| | Antes | Después |
|---|---|---|
| Líneas | 39 | 53 |
| Nota del auditor | 0 | 100 |
| Comandos en bloque de código | 0 | 9 |
| Secciones clave presentes | 1 de 5 | 5 de 5 |

El fichero corregido es más largo que el original. Recortar no era el objetivo: lo era que cada línea cambie lo que hace el agente. Casi nada del texto original ha sobrevivido, y lo que hay ahora no estaba.

Una advertencia sobre la nota: 100 significa que el fichero no tiene ninguno de los defectos que un programa sabe detectar. No significa que las reglas sean las correctas para el proyecto. Esa parte se comprueba usándolo, como explica el capítulo 4 de la guía.
