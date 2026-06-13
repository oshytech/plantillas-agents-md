<!--
Plantilla de AGENTS.md anidado para la carpeta de migraciones. OshyTech, https://oshy.tech

Cópiala a la carpeta de migraciones de tu proyecto, por ejemplo migrations/AGENTS.md.
Contiene solo lo que vale dentro de esa carpeta. La prohibición de ejecutar migraciones
fuera de local tiene que estar también en el AGENTS.md de la raíz: un fichero anidado
no siempre está cargado.
Para que Claude Code la cargue al trabajar ahí, pon a su lado un CLAUDE.md cuya única
línea sea la importación `@AGENTS.md`.

Sustituye cada marcador con la forma <descripcion-en-minusculas>, borra lo que no
aplique y borra este comentario.
-->
# Migraciones

Reglas para los cambios de esquema de esta carpeta. Se suman a las del `AGENTS.md` de la raíz.

## Comandos

Se ejecutan solo contra la base de datos local.

```bash
<comando-para-crear-una-migracion>
<comando-para-aplicar-las-pendientes>
<comando-para-deshacer-la-ultima>
<comando-para-ver-el-estado>
```

## Estructura

- Un fichero por cambio, con el nombre `<formato-del-nombre-de-fichero>`.
- El orden lo da <numero-o-marca-de-tiempo-del-nombre>. No reutilices ni renumeres.
- <donde-van-los-datos-de-referencia>

## Convenciones

- Una migración aplicada no se edita ni se borra. Para corregirla se escribe otra.
- Cada migración hace una sola cosa y funciona sobre una base de datos que ya tiene datos.
- Un cambio incompatible se hace en tres pasos, en migraciones y despliegues distintos: añadir lo nuevo sin quitar lo viejo, migrar los datos por lotes y retirar lo viejo cuando ningún código desplegado lo use.
- Renombrar una columna o una tabla es un cambio incompatible. Se hace con los tres pasos, no con un `RENAME` directo.
- Una columna nueva en una tabla con datos es anulable o tiene valor por defecto. `NOT NULL` se añade después de rellenar los valores.
- Un índice sobre una tabla grande se crea sin bloquear escrituras: <forma-de-crear-indices-sin-bloqueo>.
- Una migración de datos larga no va en la misma transacción que el cambio de esquema.
- <regla-sobre-migraciones-reversibles-o-solo-hacia-delante>

## Cómo se comprueba

- Aplica la migración en local sobre una base de datos con datos, no vacía.
- Si el proyecto usa migraciones reversibles, deshazla y vuelve a aplicarla.
- Ejecuta los tests que tocan las tablas afectadas.
- Di en el resumen si la migración bloquea alguna tabla y cuánto puede tardar con el volumen de producción.

## Límites

- No ejecutes migraciones contra ninguna base de datos que no sea la local.
- No escribas `DROP`, `TRUNCATE` ni un `DELETE` sin condición sin preguntar antes.
- No cambies el tipo de una columna que tiene datos sin preguntar antes.
- No toques la tabla de control de <herramienta-de-migraciones>.
