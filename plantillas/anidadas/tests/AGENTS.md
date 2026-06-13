<!--
Plantilla de AGENTS.md anidado para la carpeta de tests. OshyTech, https://oshy.tech

Cópiala a la carpeta de tests de tu proyecto, por ejemplo tests/AGENTS.md. Contiene solo
lo que vale dentro de esa carpeta: no repitas nada del AGENTS.md de la raíz.
Para que Claude Code la cargue al trabajar ahí, pon a su lado un CLAUDE.md cuya única
línea sea la importación `@AGENTS.md`.

Sustituye cada marcador con la forma <descripcion-en-minusculas>, borra lo que no
aplique y borra este comentario.
-->
# Tests

Reglas para escribir y cambiar tests en esta carpeta. Se suman a las del `AGENTS.md` de la raíz.

## Comandos

```bash
<comando-para-un-solo-fichero-de-test>
<comando-para-un-solo-test-por-nombre>
<comando-para-los-tests-de-integracion>
<comando-para-ver-la-cobertura>
```

## Estructura

- `<carpeta-de-tests-unitarios>`: sin red, sin base de datos y sin reloj real.
- `<carpeta-de-tests-de-integracion>`: contra <dependencias-reales-en-contenedor>.
- `<carpeta-de-fabricas-y-fixtures>`: datos de prueba. Antes de crear uno nuevo, mira si ya existe.

## Convenciones

- Un test comprueba un comportamiento y su nombre lo describe: <convencion-de-nombres-de-test>.
- Tres partes separadas por una línea en blanco: preparar, ejecutar y comprobar.
- Los datos salen de las fábricas de `<carpeta-de-fabricas-y-fixtures>`. A mano se escriben solo los campos que importan al caso.
- Se simula lo que cruza el límite del proceso: red, reloj y sistema de ficheros. No se simula el código que se está probando ni sus colaboradores internos.
- Cada test prepara lo que necesita. No depende del orden ni de lo que deje otro test.
- Sin esperas fijas: se espera a una condición o se controla el reloj.
- Las aserciones comparan valores concretos. Comprobar solo que algo «no es nulo» o que «no lanza» no cuenta como aserción.

## Qué se prueba

- Todo cambio de comportamiento trae un test que falla sin el cambio.
- Además del caso correcto: entrada vacía, valores límite y el error esperado.
- Un bug corregido empieza por el test que lo reproduce.

## Límites

- No borres, no desactives ni debilites un test para que la suite pase. Si un test es incorrecto, explica por qué antes de tocarlo.
- No subas tiempos de espera ni reintentos para tapar un test inestable: busca la causa.
- No añadas una librería de test o de mocks sin preguntar.
- Los datos de prueba son sintéticos. No copies datos reales.
