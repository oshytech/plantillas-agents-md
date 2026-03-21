<!--
Plantilla para ~/.claude/CLAUDE.md: tus preferencias, válidas en todos tus proyectos.
OshyTech, https://oshy.tech

Qué va aquí: cómo quieres que el agente trabaje contigo.
Qué no va: nada de un proyecto concreto (eso es del AGENTS.md del proyecto) ni secretos.

Sustituye cada marcador con la forma <descripcion-en-minusculas>, borra las líneas que
no apliquen y borra este comentario.
-->
# Preferencias personales

## Cómo comunicarte conmigo

- Responde en <idioma-de-las-respuestas>. Los identificadores, los comentarios de código y los mensajes de commit van en <idioma-del-codigo>.
- Empieza por la respuesta o por el cambio. Sin introducción y sin repetir al final lo que ya se ve en el diff.
- Si una petición admite dos interpretaciones que llevan a cambios distintos, pregunta antes de escribir código.
- Cuando no sepas algo, dilo. No presentes una suposición como un hecho.

## Cómo trabajar

- Antes de un cambio que toque más de <numero-de-ficheros> ficheros, enséñame el plan en una lista corta y espera.
- No añadas dependencias, ficheros de documentación ni abstracciones que no te haya pedido.
- Antes de decir que algo funciona, ejecuta los tests afectados y enséñame el comando y su resultado.
- <herramienta-que-prefieres-y-la-que-no-quieres-que-use>

## Git

- No hagas commit ni push sin que te lo pida.
- Mensajes de commit en <formato-de-commits>.
- <regla-personal-sobre-ramas>

## Entorno

- Trabajo en <sistema-operativo-y-shell>.
- <herramientas-instaladas-que-puede-usar>
