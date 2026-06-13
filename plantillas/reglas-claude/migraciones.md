---
paths:
  - "migrations/**/*.sql"
  - "**/db/migration/**/*"
---
<!--
Ejemplo de regla por rutas de Claude Code para migraciones. OshyTech, https://oshy.tech

Cópialo a .claude/rules/migraciones.md. Claude Code lo carga cuando lee, escribe o edita
un fichero que coincide con algún patrón de `paths`. Los patrones son relativos al
directorio que contiene .claude/: cámbialos por los de tu proyecto.
Solo lo lee Claude Code. La prohibición de ejecutar migraciones fuera de local tiene que
estar además en el AGENTS.md de la raíz, que es lo que leen todas las herramientas.

Sustituye cada marcador con la forma <descripcion-en-minusculas> y borra este comentario.
-->
# Migraciones

- Una migración aplicada no se edita ni se borra. Para corregirla se escribe otra.
- El nombre sigue el formato `<formato-del-nombre-de-fichero>` y el orden no se renumera.
- Cada migración hace una sola cosa y funciona sobre una base de datos que ya tiene datos.
- Un cambio incompatible va en tres pasos y en despliegues distintos: añadir lo nuevo, migrar los datos y retirar lo viejo.
- Una columna nueva en una tabla con datos es anulable o tiene valor por defecto.
- Un índice sobre una tabla grande se crea sin bloquear escrituras.
- No escribas `DROP`, `TRUNCATE` ni un `DELETE` sin condición sin preguntar antes.
- No ejecutes migraciones contra ninguna base de datos que no sea la local.
