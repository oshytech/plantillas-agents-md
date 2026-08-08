# Lista de comprobación

Veintiséis comprobaciones para un `AGENTS.md` y su `CLAUDE.md`. Cada una se contesta con sí o no. Úsala al terminar la primera versión y en cada revisión periódica (capítulo 4). Las marcadas con (A) las comprueba también el auditor.

## Carga y tamaño

- [ ] El fichero raíz tiene menos de 200 líneas. (A)
- [ ] La cadena más larga de ficheros (raíz más anidados hasta la carpeta más profunda en la que se trabaja) suma menos de 32.768 bytes. (A, para cada fichero por separado)
- [ ] Has comprobado en una sesión nueva que el agente responde con datos que solo están en el fichero.
- [ ] Las reglas que protegen de un daño serio están en el fichero raíz, no en un anidado ni en una regla por rutas.
- [ ] Ningún fichero anidado repite contenido del fichero raíz.

## Comandos

- [ ] Los comandos están en un bloque de código, uno por línea. (A)
- [ ] Has ejecutado cada comando del fichero y todos funcionan en una copia limpia del repositorio.
- [ ] Hay un comando para lanzar un solo test.
- [ ] Están los comandos de comprobación: lint, tipos, formato y build, los que existan en el proyecto.
- [ ] Ningún comando citado dentro de un párrafo falta en el bloque. (A)

## Contenido

- [ ] Están las cinco secciones clave: comandos, estructura, convenciones, pruebas y límites. (A)
- [ ] El mapa dice dónde va el código nuevo y qué puede importar de qué.
- [ ] Cada línea de convenciones pasa la prueba: si la borro, el agente haría algo distinto y peor.
- [ ] No hay frases vagas del tipo «código limpio» o «buenas prácticas». (A)
- [ ] Cada prohibición dice qué hacer en su lugar.
- [ ] No hay reglas de formato que ya aplique el formateador o el linter.
- [ ] Como mucho dos reglas llevan énfasis en mayúsculas. (A)
- [ ] No queda ningún marcador de plantilla sin rellenar ni líneas repetidas. (A)

## Límites y seguridad

- [ ] Hay una lista de «no toques» y otra de «pregunta antes de», separadas.
- [ ] El fichero no contiene secretos, tokens ni contraseñas, tampoco de entornos de prueba. (A)
- [ ] El fichero no contiene rutas absolutas de la máquina de nadie. (A)
- [ ] Todas las rutas que cita existen en el repositorio. (A, con la opción de raíz)
- [ ] Hay una definición de terminado con comandos que tienen que pasar.

## AGENTS.md y CLAUDE.md

- [ ] Las instrucciones del proyecto están en `AGENTS.md` y `CLAUDE.md` empieza con la importación `@AGENTS.md`. (A)
- [ ] `CLAUDE.md` no repite líneas de `AGENTS.md`; debajo de la importación solo hay contenido específico de Claude Code. (A)
- [ ] `AGENTS.md` no contiene importaciones con `@`: Codex no las resuelve. (A)

## Cómo pasar la parte automática

Desde la raíz de tu repositorio, con la ruta en la que tengas el script:

```bash
python3 herramientas/auditar-instrucciones.py --raiz . AGENTS.md CLAUDE.md
```

Lo que el auditor no puede juzgar es si una regla es la adecuada para tu proyecto. Esas comprobaciones, las que no llevan (A), son las que justifican leer el fichero entero con calma de vez en cuando.
