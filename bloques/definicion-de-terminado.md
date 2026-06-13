<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: definición de terminado

## Cuándo incluirla

Siempre. Sin ella, el agente da la tarea por cerrada cuando el código compila o cuando ha escrito la última línea, y eres tú quien descubre que no pasó los tests.

Tiene que ser una lista que el agente pueda recorrer y comprobar por sí mismo, con comandos. La variante breve sirve para casi cualquier proyecto. La detallada añade condiciones por tipo de cambio y lo que debe contar al terminar.

## Variante breve

````markdown
## Terminado significa

- `<comando-de-tests>` pasa.
- `<comando-de-lint>` y `<comando-de-comprobacion-de-tipos>` terminan sin errores.
- El cambio tiene su test.
- No quedan trazas de depuración ni código comentado.
````

## Variante detallada

````markdown
## Terminado significa

Para cualquier cambio:

- `<comando-de-tests>` pasa completo, no solo el test que has tocado.
- `<comando-de-lint>`, `<comando-de-formato>` y `<comando-de-comprobacion-de-tipos>` terminan sin errores.
- `<comando-de-build>` termina.
- El cambio de comportamiento tiene un test que falla sin él.
- No quedan trazas de depuración, código comentado ni pendientes sin dueño.
- El diff solo contiene lo que pedía la tarea.

Además, según el cambio:

- Endpoint nuevo o modificado: <documentacion-o-contrato-que-hay-que-actualizar>.
- Cambio de esquema: migración nueva y <comprobacion-de-la-migracion>.
- Variable de configuración nueva: añadida a `.env.example` y a <documento-de-configuracion>.
- Cambio visible para el usuario: entrada en `<fichero-de-cambios>`.

Al terminar, di:

- Qué has cambiado y en qué ficheros.
- Qué comandos has ejecutado y con qué resultado. Si alguno ha fallado o no has podido ejecutarlo, dilo tal cual.
- Qué queda fuera y qué te ha generado dudas.
````

## Al adaptarla

- Cada condición lleva su comando. «El código está probado» no se puede comprobar; «`<comando-de-tests>` pasa» sí.
- La petición de contar qué ha fallado es la que más confianza da. Sin ella, el resumen tiende a contar solo lo que ha salido bien.
- Si la suite completa tarda demasiado para lanzarla en cada tarea, dilo aquí e indica qué subconjunto vale.
