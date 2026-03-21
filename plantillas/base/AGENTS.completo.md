<!--
Plantilla de AGENTS.md completo: todas las secciones. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez antes de dejarlo escrito.
3. Borra las secciones que no necesites. Un fichero corto que se cumple vale más que
   uno completo que se ignora. Borra también este comentario.
-->
# <nombre-del-proyecto>

<que-hace-el-proyecto-y-para-quien>. <lenguaje-framework-y-version>, <base-de-datos-o-servicios-de-los-que-depende>.

## Comandos

```bash
<comando-para-instalar-dependencias>
<comando-para-levantar-servicios-locales>     # base de datos, colas
<comando-para-arrancar-en-local>              # queda en <url-local>
<comando-para-todos-los-tests>
<comando-para-un-solo-test>                   # el que usas mientras trabajas
<comando-de-lint>
<comando-de-formato>
<comando-de-comprobacion-de-tipos>
<comando-de-build>
```

Mientras trabajas ejecuta solo el test afectado. La suite completa, al final.

## Estructura

```text
<directorio-del-codigo>/
  <capa-o-modulo-de-entrada>/      <que-contiene>
  <capa-o-modulo-de-negocio>/      <que-contiene>
  <capa-o-modulo-de-datos>/        <que-contiene>
<directorio-de-tests>/             <como-se-organizan>
<directorio-de-migraciones>/       <herramienta-y-formato-del-nombre>
<directorio-generado>/             generado por <herramienta>; no se edita
docs/                              decisiones y guías; ver «Más contexto»
```

Dependencias permitidas entre capas: <regla-de-dependencias-entre-capas>.

## Convenciones

- <regla-de-nombres-que-no-impone-el-linter>
- <patron-obligatorio-para-errores>
- <patron-obligatorio-para-acceso-a-datos>
- <libreria-interna-que-hay-que-usar-en-lugar-de-la-alternativa-habitual>
- <error-que-el-agente-ya-ha-cometido-y-la-forma-correcta>
- Sigue el estilo del fichero que tocas. El formato lo aplica <herramienta-de-formato>; no lo discutas a mano.
- Antes de crear una utilidad, busca si existe en `<directorio-de-utilidades-compartidas>`.

## Pruebas

- Un cambio de comportamiento lleva un test que falla sin el cambio. Un bug corregido lleva el test que lo reproduce.
- Tests unitarios en `<ubicacion-de-tests-unitarios>`, sin red ni base de datos. Tests de integración en `<ubicacion-de-tests-de-integracion>`, contra <dependencias-reales-o-simuladas>.
- Se simula solo lo que cruza un límite del proceso: red, reloj, sistema de ficheros. No simules el código que estás probando.
- No borres ni debilites un test para que pase. Si un test es incorrecto, explica por qué antes de cambiarlo.
- Datos de prueba: <fabricas-o-fixtures-y-donde-estan>.

## Git y pull requests

- Rama desde `<rama-principal>`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños, uno por cambio lógico, en formato <formato-de-commits>.
- La descripción de la pull request dice qué cambia, por qué y cómo se ha probado.
- No hagas commit, `git push` ni abras una pull request sin que te lo pidan.
- No reescribas historia compartida: sin `git push --force` ni `git rebase` sobre ramas publicadas.

## Seguridad y secretos

- No leas ni escribas `.env` ni ficheros de credenciales. La lista de variables está en `.env.example`.
- Un secreto no aparece en el código, en los tests, en los logs ni en los mensajes de commit.
- La entrada externa se valida en <punto-de-validacion>. Las consultas van parametrizadas.
- Cada endpoint nuevo declara quién puede llamarlo: <mecanismo-de-autorizacion>.

## Dependencias

- No añadas ni actualices dependencias sin preguntar. Di cuál, para qué y qué alternativa has descartado.
- El fichero de bloqueo cambia solo a través de <gestor-de-paquetes>; no lo edites a mano.

## Límites

No toques:

- `<directorio-generado>` y `<directorio-de-terceros>`.
- Migraciones ya aplicadas en `<directorio-de-migraciones>`.
- <pipeline-de-ci-y-configuracion-de-despliegue>.

Pregunta antes de:

- Cambiar un contrato público: API, esquema de base de datos, formato de eventos.
- Borrar código que parece muerto o cambiar más ficheros de los que pide la tarea.
- <otra-accion-que-requiere-permiso>.

## Comunicación

- Si la tarea admite dos interpretaciones que llevan a cambios distintos, pregunta antes de escribir código.
- Si algo falla y no encuentras la causa en dos intentos, para y cuenta qué has probado.
- No des por hecho que un comando ha funcionado: enseña el comando y su resultado.

## Definición de terminado

- Los comandos de tests, lint y tipos terminan sin errores.
- El cambio tiene tests y no rompe los existentes.
- La documentación que describe lo que has cambiado está actualizada.
- No quedan restos de depuración, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.

## Más contexto

Lee estos documentos solo cuando la tarea los toque:

- `<ruta-del-documento-de-arquitectura>`: antes de mover código entre capas o crear un módulo.
- `<ruta-de-las-decisiones-de-arquitectura>`: antes de proponer un cambio de librería o de patrón.
- `<ruta-de-la-guia-de-operacion>`: antes de tocar despliegue o configuración de entornos.
