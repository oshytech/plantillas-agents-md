<!--
Plantilla de AGENTS.md: proyecto legacy, sin tests fiables ni documentación al día.
OshyTech, https://oshy.tech

Esta plantilla no depende del lenguaje. Lo que fija es la forma de trabajar: caracterizar
el comportamiento antes de cambiarlo, hacer el cambio más pequeño posible y no tocar las
zonas frágiles sin permiso.

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Escribe los comandos que de verdad usa el equipo, aunque sean feos. Si algo solo se
   puede comprobar a mano, describe los pasos.
3. Rellena la tabla de zonas frágiles con lo que el equipo ya sabe. Es la sección que
   más problemas evita.
4. Borra este comentario.
-->
# <nombre-del-proyecto>

<que-hace-el-sistema-y-quien-depende-de-el>. Código en <lenguaje-y-version-del-runtime>, en producción desde hace años, con pocos tests y documentación desfasada.

El comportamiento actual es la especificación, incluidos los comportamientos que parecen errores: puede haber clientes, informes o integraciones que dependan de ellos.

## Comandos

```bash
<comando-para-preparar-el-entorno>         # dependencias y configuración local
<comando-de-build>                         # compilar o empaquetar
<comando-para-arrancar-en-local>           # queda en <url-local>
<comando-para-los-tests-existentes>        # tardan <duracion-aproximada>
<comando-para-un-solo-test>                # el que usas mientras trabajas
<comando-para-los-tests-de-caracterizacion>
<comando-de-lint-si-existe>
```

Comprobación manual cuando no hay test que cubra el cambio: <pasos-de-la-comprobacion-manual>.

## Mapa y zonas frágiles

```text
<directorio-principal>/            la mayor parte de la lógica de negocio
<directorio-de-terceros>/          código de terceros copiado al repositorio; no se edita
<directorio-generado>/             lo genera <herramienta-generadora>; no se edita a mano
<directorio-de-scripts>/           scripts de operación; algunos se ejecutan en producción
<directorio-de-caracterizacion>/   tests que fijan el comportamiento actual
<fichero-de-hallazgos>             lo que se va descubriendo sobre el sistema
```

| Zona | Por qué es frágil | Qué hacer |
|---|---|---|
| `<ruta-fragil-uno>` | <motivo-por-ejemplo-calculos-de-facturacion-sin-tests> | Pregunta antes de tocarla |
| `<ruta-fragil-dos>` | <motivo-por-ejemplo-esquema-compartido-con-otra-aplicacion> | No cambies tablas ni columnas |
| `<ruta-fragil-tres>` | <motivo-por-ejemplo-integracion-con-un-sistema-externo> | Solo con tests de caracterización previos |

## Cómo se trabaja aquí

Sigue este orden en cada tarea. No te saltes pasos aunque el cambio parezca trivial.

1. Lee el código que vas a cambiar y a quién lo llama. Busca también usos que no salen en una búsqueda de símbolos: nombres en cadenas de texto, configuración, plantillas, SQL, tareas programadas y reflexión.
2. Di qué has entendido y qué vas a cambiar antes de editar.
3. Si no hay test que cubra ese código, escribe primero un test de caracterización: ejecuta el código actual con entradas representativas y fija como resultado esperado lo que devuelve hoy, sea correcto o no.
4. Haz el cambio mínimo que resuelve la tarea.
5. Ejecuta los tests de caracterización y los existentes. Si uno cambia de resultado y no era el objetivo de la tarea, has roto algo: deshaz y replantea.
6. Apunta en `<fichero-de-hallazgos>` lo que hayas aprendido y no estuviera escrito.

## Convenciones de cambio mínimo

- El diff contiene solo las líneas que la tarea necesita. Sin reformatear, sin reordenar imports, sin renombrar y sin mover código de sitio.
- Imita el estilo del fichero que tocas, también cuando no te guste: nombres, sangrado, manejo de errores.
- No aproveches la tarea para refactorizar, modernizar la sintaxis ni sustituir una librería. Si ves una mejora, proponla aparte.
- No borres código que parece muerto. Que no encuentres quién lo llama no demuestra que no se use. Apúntalo como hallazgo.
- Un error que encuentres de paso no se corrige: se apunta. Corregirlo puede cambiar un resultado del que alguien depende.
- El código tiene que funcionar en <version-del-runtime-en-produccion>. No uses sintaxis ni funciones de versiones posteriores.
- No actualices dependencias, ni siquiera versiones de parche.
- Código nuevo sí puede ser limpio: una función nueva, bien nombrada y con tests, llamada desde el código viejo con el menor contacto posible.

## Pruebas de caracterización

- Viven en `<directorio-de-caracterizacion>` y se nombran por lo que fijan: <convencion-de-nombres-de-los-tests>.
- Fijan lo que el código hace, no lo que debería hacer. Si el resultado actual parece un error, el test lo fija igual y lleva un comentario que lo dice.
- Entradas que hay que cubrir: el caso habitual, valores vacíos y nulos, los límites y al menos un dato real anonimizado de <origen-de-datos-de-ejemplo>.
- Lo que no es determinista (fechas, identificadores, orden de resultados) se fija o se normaliza antes de comparar.
- Si un test de caracterización falla después de tu cambio, no actualices el resultado esperado para que pase. Solo se actualiza cuando cambiar ese comportamiento es el objetivo de la tarea, y se dice en el resumen.

## Git

- Rama desde `<rama-principal>`: `<prefijo-de-rama>/<descripcion-corta>`.
- Los tests de caracterización van en un commit propio, anterior al del cambio.
- Un commit, un propósito. Nunca un commit de formato mezclado con un cambio de lógica.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `<directorio-de-terceros>` y `<directorio-generado>`.
- El esquema de la base de datos ni los datos: sin `ALTER`, `UPDATE` ni `DELETE`.
- Los scripts de `<directorio-de-scripts>` y la configuración de despliegue.
- Ficheros con credenciales o configuración de producción.

Pregunta antes de:

- Tocar cualquier ruta de la tabla de zonas frágiles.
- Cambiar un comportamiento observable desde fuera: salida de una API, formato de un fichero, texto de un correo, resultado de un cálculo.
- Cambiar más de <numero-maximo-de-ficheros> ficheros en una tarea.
- Añadir una dependencia o una herramienta al build.

## Terminado significa

- Los tests existentes y los de caracterización dan el mismo resultado que antes, salvo el cambio pedido.
- El diff no contiene nada ajeno a la tarea.
- Has resumido qué has cambiado, qué tests de caracterización has añadido, qué has comprobado a mano y qué hallazgos has apuntado.
- Has dicho qué no has podido verificar. En este proyecto, lo no verificado se da por roto.
