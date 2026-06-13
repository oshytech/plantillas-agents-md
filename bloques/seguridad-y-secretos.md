<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: seguridad y secretos

## Cuándo incluirla

En cualquier proyecto que maneje credenciales, datos personales o entrada de usuarios, que son casi todos. La variante breve cubre lo que ningún proyecto debería omitir. La detallada conviene en servicios expuestos a internet o con datos personales.

Ten presente el alcance: lo que escribes aquí orienta al agente, no le impide nada. Lo que tenga que ser imposible se configura fuera del fichero de instrucciones, con los permisos de la herramienta, las protecciones del servidor de git y credenciales que no den acceso a producción.

## Variante breve

````markdown
## Seguridad

- No leas, imprimas ni escribas `.env` ni ficheros de credenciales. Los nombres de las variables están en `.env.example`.
- Ningún secreto en el código, en los tests ni en los mensajes de commit. Si encuentras uno, dilo y no lo copies en la respuesta.
- No registres en los logs tokens, contraseñas ni datos personales.
````

## Variante detallada

````markdown
## Seguridad

Secretos:

- No leas, imprimas ni escribas `.env` ni ficheros de credenciales. Los nombres de las variables están en `.env.example`.
- Una variable de configuración nueva se añade a `.env.example` con un valor de ejemplo que no funcione, y a `<modulo-de-configuracion>`.
- Ningún secreto en el código, en los tests, en los fixtures ni en los mensajes de commit. Si encuentras uno, dilo y no lo copies en la respuesta.

Entrada y salida:

- Toda entrada externa se valida en <capa-de-entrada> con <libreria-de-validacion> antes de usarse.
- Las consultas a la base de datos van parametrizadas. No se construye SQL concatenando texto.
- No registres en los logs tokens, contraseñas ni <datos-personales-del-proyecto>.
- Los mensajes de error que salen al cliente no incluyen trazas ni detalles internos.

Permisos:

- Un endpoint nuevo declara quién puede llamarlo con <mecanismo-de-autorizacion>. Sin esa declaración no está terminado.
- No desactives ni rodees una comprobación de autenticación, autorización o validación para que algo funcione. Si estorba, dilo.

Entornos:

- Trabaja solo contra <entorno-local>. No ejecutes nada contra <entornos-compartidos-o-de-produccion>.
- No hagas peticiones a servicios externos reales desde los tests.

Pregunta antes de:

- Tocar código de <zonas-sensibles>.
- Añadir una dependencia que maneje criptografía, autenticación o serialización.
````

## Al adaptarla

- Escribe en positivo lo que sí se permite: «trabaja solo contra el entorno local» se cumple mejor que una lista de entornos prohibidos.
- No pongas aquí valores reales, tampoco de desarrollo. El fichero se versiona y viaja en cada sesión.
- Repasa qué reglas de este bloque puedes convertir en configuración de permisos. Esas dejan de depender de que el agente las recuerde.
