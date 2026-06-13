<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: límites

## Cuándo incluirla

Siempre. Es la sección que evita los cambios que nadie pidió: el fichero generado editado a mano, la migración ya aplicada reescrita, la dependencia añadida por comodidad.

Sepárala en dos listas con consecuencias distintas: lo que no se toca y lo que se consulta antes. Mezclarlas en una sola lista de prohibiciones hace que el agente se bloquee ante cambios legítimos o que ignore la lista entera. La variante detallada añade el motivo de cada límite, que ayuda al agente a decidir en los casos que no previste.

## Variante breve

````markdown
## Límites

No toques:

- `<directorio-o-fichero-generado>`: lo genera <herramienta>.
- `<fichero-o-directorio-que-no-se-edita>`.

Pregunta antes de:

- Añadir o actualizar una dependencia.
- Cambiar <contrato-publico-o-esquema>.
- Borrar código o ficheros que no has creado en esta tarea.
````

## Variante detallada

````markdown
## Límites

No toques:

- `<directorio-generado>`: lo genera `<comando-que-lo-genera>`. Si está mal, cambia el origen y vuelve a generarlo.
- `<directorio-de-migraciones-aplicadas>`: ya se han ejecutado en otros entornos. Un cambio de esquema es una migración nueva.
- `<ficheros-de-configuracion-de-ci-o-despliegue>`: afectan a todo el equipo.
- `<codigo-de-terceros-copiado-al-repositorio>`: se actualiza desde su origen.
- Los ficheros de bloqueo de dependencias, salvo a través del gestor de paquetes.

Pregunta antes de:

- Añadir, quitar o actualizar una dependencia.
- Cambiar <contrato-publico>: rompe a <quien-lo-consume>.
- Cambiar el esquema de la base de datos.
- Borrar o renombrar algo que no has creado en esta tarea.
- Tocar más de <numero> ficheros para una tarea que parecía pequeña. Suele indicar que el planteamiento no es el bueno.
- Cambiar <zona-fragil-del-proyecto>: <motivo>.

Alcance:

- Haz lo que pide la tarea. Si ves otro problema, anótalo al final de tu respuesta; no lo arregles sin que te lo pidan.
- No reformatees ni reorganices código que no estás cambiando.
- Si para terminar necesitas saltarte uno de estos límites, para y explica por qué.
````

## Al adaptarla

- Cada límite nombra una ruta o una acción concreta. «Ten cuidado con la configuración» no es un límite.
- Si la lista de «no toques» pasa de ocho o diez entradas, el agente dejará de distinguir las graves. Conserva las que protegen de un daño difícil de deshacer.
- Un límite que no admite excepciones se refuerza fuera del fichero: permisos de la herramienta, protección de ramas, revisión obligatoria.
