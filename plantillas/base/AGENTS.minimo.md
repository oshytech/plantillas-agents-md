<!--
Plantilla de AGENTS.md mínimo: lo imprescindible para cualquier proyecto. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez antes de dejarlo escrito.
3. Borra este comentario.
-->
# <nombre-del-proyecto>

<que-hace-el-proyecto-en-una-frase>. <lenguaje-framework-y-version>.

## Comandos

```bash
<comando-para-instalar-dependencias>
<comando-para-arrancar-en-local>
<comando-para-todos-los-tests>
<comando-para-un-solo-test>          # el que usas mientras trabajas
<comando-de-lint-y-formato>
```

## Estructura

- `<directorio-del-codigo>`: <que-contiene-y-como-se-organiza>.
- `<directorio-de-tests>`: <como-se-organizan-y-se-nombran-los-tests>.
- `<directorio-generado-o-de-terceros>`: no se edita a mano.

## Convenciones

- <regla-que-no-se-deduce-leyendo-el-codigo>
- <error-que-el-agente-ya-ha-cometido-y-la-forma-correcta>
- El formato lo aplica <herramienta-de-formato>. No reformatees ficheros que no tocas.

## Pruebas

- Un cambio de comportamiento lleva un test que falla sin el cambio.
- No borres ni debilites un test para que pase. Si un test estorba, dilo.

## Límites

- No toques: <rutas-que-no-se-tocan>.
- Pregunta antes de añadir una dependencia, cambiar el esquema de datos o <otra-accion-que-requiere-permiso>.
- No leas ni escribas ficheros con secretos (`.env`, credenciales).
- No hagas `git push` ni abras una pull request sin que te lo pidan.
- Una tarea está terminada cuando los tests y el lint pasan y has dicho qué has cambiado y cómo lo has probado.
