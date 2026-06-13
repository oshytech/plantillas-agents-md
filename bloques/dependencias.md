<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: dependencias

## Cuándo incluirla

Cuando añadir una librería tiene coste en tu proyecto: tamaño del bundle, licencias, superficie de seguridad o mantenimiento. Y siempre que el agente tienda a resolver con un paquete nuevo lo que ya resuelve una utilidad del repositorio.

La variante breve basta para una aplicación. La detallada conviene en librerías publicadas, monorepos y proyectos con política de licencias.

## Variante breve

````markdown
## Dependencias

- No añadas ni actualices dependencias sin preguntar. Di cuál, para qué y qué alternativa hay con lo que ya está instalado.
- Las dependencias se gestionan con <gestor-de-paquetes>. No edites a mano el fichero de bloqueo.
- Antes de proponer una librería, busca si el proyecto ya tiene una para lo mismo en `<fichero-de-dependencias>`.
````

## Variante detallada

````markdown
## Dependencias

Antes de proponer una:

- Busca en `<fichero-de-dependencias>` y en `<directorio-de-utilidades>` si el proyecto ya resuelve eso.
- Si son menos de <numero> líneas de código propio, escríbelas.

Si hace falta, pregunta e indica:

- Qué paquete y qué versión.
- Para qué se necesita y por qué no vale lo que ya hay.
- Su licencia y si es de ejecución o solo de desarrollo.

Cómo se añaden:

- Con `<comando-para-anadir-una-dependencia>`. El fichero de bloqueo cambia solo a través del gestor de paquetes y va en el mismo commit.
- Las de desarrollo se declaran como tales con `<comando-para-anadir-una-dependencia-de-desarrollo>`.
- Versiones <politica-de-versiones>.

Lo que no se hace:

- Actualizar una dependencia dentro de una tarea que no va de eso. Una actualización es un cambio propio, con su prueba.
- Cambiar de versión mayor sin leer sus notas de cambios.
- Añadir una segunda librería para algo que ya cubre <libreria-elegida-por-el-proyecto>.
- Copiar al repositorio el código de un paquete para evitar declararlo.

Librerías ya elegidas: <tarea> con `<libreria>`; <otra-tarea> con `<otra-libreria>`.
````

## Al adaptarla

- La lista de librerías ya elegidas evita muchas propuestas innecesarias. Mantenla corta: las cuatro o cinco que el agente no adivinaría.
- En una librería publicada, añade la diferencia entre dependencias propias y dependencias que debe aportar quien la usa.
- Si tienes un comando que audita vulnerabilidades o licencias, ponlo en el bloque de comandos y cítalo aquí.
