<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: arquitectura

## Cuándo incluirla

Cuando el proyecto tiene una regla sobre dónde va cada cosa o sobre qué puede depender de qué. Si el código es una sola carpeta sin capas, basta con dos líneas en la descripción.

No es el sitio para explicar la arquitectura a una persona. Responde a dos preguntas del agente: dónde pongo lo nuevo y qué puedo importar desde aquí. La variante detallada conviene cuando hay capas con dependencias prohibidas o zonas que no se editan.

## Variante breve

````markdown
## Estructura

- `<directorio-de-entrada>`: <que-contiene>.
- `<directorio-de-logica>`: <que-contiene>.
- `<directorio-de-datos>`: <que-contiene>.
- `<directorio-generado>`: generado por <herramienta>; no se edita.

<capa-de-logica> no importa nada de <capa-de-entrada>.
````

## Variante detallada

````markdown
## Estructura

```text
<directorio-del-codigo>/
  <capa-de-entrada>/      HTTP, mensajes o línea de comandos: traduce y delega
  <capa-de-aplicacion>/   casos de uso; orquesta y abre transacciones
  <capa-de-dominio>/      reglas de negocio; sin dependencias de framework
  <capa-de-infraestructura>/   base de datos, clientes externos
<directorio-de-tests>/    misma estructura que el código
<directorio-generado>/    generado por <herramienta>; no se edita
```

Dependencias permitidas: <capa-de-entrada> usa <capa-de-aplicacion>, que usa <capa-de-dominio>. <capa-de-dominio> no importa de ninguna otra. <capa-de-infraestructura> implementa las interfaces que declara <capa-de-dominio>.

Dónde va lo nuevo:

- Un endpoint nuevo: <ficheros-que-hay-que-crear-o-tocar>.
- Una regla de negocio nueva: en <capa-de-dominio>, con su test.
- Una integración externa nueva: interfaz en <capa-de-dominio>, implementación en <capa-de-infraestructura>.

Como modelo de un módulo bien hecho, copia la estructura de `<modulo-de-referencia>`.

Antes de crear un módulo o mover código entre capas, lee `<ruta-del-documento-de-arquitectura>`.
````

## Al adaptarla

- Diez o quince líneas de mapa. El agente puede listar directorios; lo que no sabe es qué significa cada uno.
- La regla de dependencias es la línea más valiosa del bloque. Si además la comprueba un test de arquitectura, dilo y pon su comando.
- Nombrar un módulo de referencia ahorra muchas reglas: el agente copia lo que ve.
