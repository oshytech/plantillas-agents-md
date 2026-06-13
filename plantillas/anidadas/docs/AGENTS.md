<!--
Plantilla de AGENTS.md anidado para la carpeta de documentación. OshyTech, https://oshy.tech

Cópiala a la carpeta de documentación, por ejemplo docs/AGENTS.md. Contiene solo lo que
vale dentro de esa carpeta: no repitas nada del AGENTS.md de la raíz.
Para que Claude Code la cargue al trabajar ahí, pon a su lado un CLAUDE.md cuya única
línea sea la importación `@AGENTS.md`.

Sustituye cada marcador con la forma <descripcion-en-minusculas>, borra lo que no
aplique y borra este comentario.
-->
# Documentación

Reglas para escribir y cambiar los documentos de esta carpeta. Se suman a las del `AGENTS.md` de la raíz.

## Comandos

```bash
<comando-para-previsualizar-la-documentacion>
<comando-para-comprobar-enlaces>
<comando-de-lint-de-markdown>
<comando-de-build-de-la-documentacion>
```

## Estructura

- `<carpeta-de-guias>`: cómo hacer una tarea, paso a paso.
- `<carpeta-de-referencia>`: qué hay y cómo se llama: API, configuración y comandos.
- `<carpeta-de-decisiones>`: decisiones de arquitectura, una por fichero y numeradas. Una decisión aceptada no se reescribe: se añade otra que la sustituye.
- `<fichero-de-indice>`: todo documento nuevo se enlaza desde aquí.

## Convenciones

- Idioma: <idioma-de-la-documentacion>. Trato al lector: <tratamiento-al-lector>.
- Cada documento responde a una pregunta y lo dice en su primer párrafo. Si responde a dos, son dos documentos.
- Se escribe lo que el lector tiene que hacer, en el orden en que lo hace.
- Los comandos van en bloques de código con el lenguaje declarado, y se han ejecutado antes de escribirlos.
- Los ejemplos usan datos inventados y dominios de ejemplo. Sin datos reales, sin secretos y sin rutas de la máquina de nadie.
- Enlaces relativos entre documentos del repositorio. Enlaces absolutos solo hacia fuera.
- Un solo título de primer nivel por fichero. Los títulos describen el contenido: nada de «Introducción» ni «Notas».
- Nombres de fichero en minúsculas y con guiones: <convencion-de-nombres-de-fichero>.
- Lo que el código ya dice y cambia a menudo (listas de campos, firmas) no se copia: se enlaza a la fuente o se genera.

## Cómo se comprueba

- Tras cambiar un comando o un ejemplo, ejecútalo.
- Lanza la comprobación de enlaces y el lint antes de terminar.
- Si has cambiado código que algún documento describe, busca el nombre antiguo en esta carpeta y actualiza lo que encuentres.

## Límites

- No cambies el nombre ni la ruta de un documento publicado sin dejar una redirección o actualizar todos los enlaces.
- No edites las decisiones de arquitectura aceptadas ni `<carpeta-de-documentacion-generada>`.
- No borres documentación porque parezca antigua: pregunta.
- No inventes comportamiento. Si no puedes comprobar algo en el código, dilo en lugar de escribirlo como un hecho.
