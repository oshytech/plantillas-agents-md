<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: testing

## Cuándo incluirla

Siempre que el proyecto tenga tests, y con más motivo si quieres que el agente los escriba. Sin esta sección, el agente decide por su cuenta qué probar, dónde y con qué simulaciones, y tiende a escribir tests que pasan en lugar de tests que comprueban.

La variante breve fija las dos reglas que evitan los peores atajos. La detallada añade niveles de test, datos y simulaciones.

## Variante breve

````markdown
## Pruebas

- Un cambio de comportamiento lleva un test que falla sin el cambio. Un bug corregido lleva el test que lo reproduce.
- No borres ni debilites un test para que pase. Si un test es incorrecto, explica por qué antes de cambiarlo.
- Los tests van en `<ubicacion-de-los-tests>` y se nombran <convencion-de-nombres>.
````

## Variante detallada

````markdown
## Pruebas

Niveles:

- Unitarios en `<ubicacion-de-tests-unitarios>`: sin red, sin base de datos y sin reloj real. Son la opción por defecto.
- De integración en `<ubicacion-de-tests-de-integracion>`: contra <dependencias-reales-en-contenedor>. Para acceso a datos y flujos completos.
- De extremo a extremo en `<ubicacion-de-tests-e2e>`: solo para <flujos-criticos>.

Qué se espera de un cambio:

- Un test que falla sin el cambio. Para un bug, el test que lo reproduce va primero.
- Además del caso correcto: entrada inválida, valores límite y el error esperado.
- Para un endpoint: petición correcta, entrada inválida y falta de permisos.

Cómo se escriben:

- El nombre describe el comportamiento: <convencion-de-nombres>.
- Los datos salen de `<fabricas-o-fixtures>`.
- Se simula lo que cruza el límite del proceso: red, reloj, sistema de ficheros. No se simula el código que se está probando.
- Sin esperas fijas ni dependencia del orden de ejecución.

Qué no vale:

- Borrar, desactivar o debilitar un test para que la suite pase.
- Subir tiempos de espera o reintentos para tapar un test inestable.
- Tests que solo comprueban que algo no lanza.
````

## Al adaptarla

- La regla que impide debilitar tests es la que más protege. No la quites al recortar.
- Los comandos para lanzar tests van en el bloque de comandos, no aquí.
- Si los tests viven en una carpeta propia, valora mover la variante detallada a un `AGENTS.md` anidado en ella.
