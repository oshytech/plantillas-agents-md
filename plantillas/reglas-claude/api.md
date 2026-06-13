---
paths:
  - "src/api/**/*.ts"
  - "src/modules/**/*.routes.ts"
---
<!--
Ejemplo de regla por rutas de Claude Code para los endpoints de una API. OshyTech, https://oshy.tech

Cópialo a .claude/rules/api.md. Claude Code lo carga cuando lee, escribe o edita un
fichero que coincide con algún patrón de `paths`. Los patrones son relativos al
directorio que contiene .claude/: cámbialos por los de tu proyecto.
Solo lo lee Claude Code. Lo que deban cumplir también otras herramientas va en AGENTS.md.

Sustituye cada marcador con la forma <descripcion-en-minusculas> y borra este comentario.
-->
# Endpoints de la API

- Todo endpoint valida su entrada con un esquema antes de llamar a la lógica: cuerpo, parámetros de ruta y de consulta.
- Todo endpoint declara quién puede llamarlo con <mecanismo-de-autorizacion>. Un endpoint público lo dice de forma explícita.
- Una ruta no contiene lógica de negocio: valida, llama a un servicio y traduce el resultado.
- Los errores salen con el formato común de `<fichero-del-formato-de-error>`. Una ruta no monta respuestas de error a mano.
- Códigos de estado: `201` al crear, `204` al borrar sin cuerpo, `404` si el recurso no existe para quien pregunta.
- Las listas se paginan siempre, con <esquema-de-paginacion>.
- Un cambio en la ruta, en los campos o en los códigos de un endpoint publicado es un cambio de contrato: pregunta antes.
- Al añadir o cambiar un endpoint, actualiza <ubicacion-de-la-documentacion-de-la-api> y añade tests de entrada inválida y de falta de permisos.
