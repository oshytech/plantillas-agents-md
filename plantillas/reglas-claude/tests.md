---
paths:
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/*.spec.ts"
---
<!--
Ejemplo de regla por rutas de Claude Code para ficheros de test. OshyTech, https://oshy.tech

Cópialo a .claude/rules/tests.md. Claude Code lo carga cuando lee, escribe o edita un
fichero que coincide con algún patrón de `paths`. Los patrones son relativos al
directorio que contiene .claude/: cámbialos por los de tu proyecto.
Sirve para tests repartidos junto al código, donde un AGENTS.md anidado no llega.
Solo lo lee Claude Code. Lo que deban cumplir también otras herramientas va en AGENTS.md.

Sustituye cada marcador con la forma <descripcion-en-minusculas> y borra este comentario.
-->
# Tests

- El nombre del test describe el comportamiento esperado, no la función que llama.
- Tres partes separadas por una línea en blanco: preparar, ejecutar y comprobar.
- Los datos de prueba salen de `<carpeta-de-fabricas>`. A mano, solo los campos que importan al caso.
- Se simula la red, el reloj y el sistema de ficheros. No se simula el módulo que se está probando.
- Sin esperas fijas: se espera a una condición o se usan temporizadores falsos.
- Un bug corregido empieza por el test que lo reproduce.
- No borres ni debilites un test para que pase. Si es incorrecto, explica por qué antes de tocarlo.
- Para lanzar solo el fichero que estás editando: `<comando-para-un-solo-fichero-de-test>`.
