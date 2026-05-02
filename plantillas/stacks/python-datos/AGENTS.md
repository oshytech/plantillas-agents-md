<!--
Plantilla de AGENTS.md: pipeline de datos en Python. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. La plantilla supone uv, Ruff, mypy y pytest, y pipelines
   que reciben la fecha como argumento. Ajusta el comando de ejecución al tuyo.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-proyecto>

<que-datos-mueve-y-para-quien>. Pipelines por lotes en Python <version-de-python> con <pandas-o-polars>, que leen de <fuentes> y escriben en <destino>, orquestados con <orquestador>.

## Comandos

```bash
uv sync                                                              # dependencias, en .venv
uv run python -m <paquete>.pipelines.<nombre-del-pipeline> --date <fecha-iso> --target dev   # un pipeline, en desarrollo
uv run pytest                                                        # todos los tests
uv run pytest tests/transform/test_<modulo>.py::<nombre-del-test>    # un test
uv run ruff check .                                                  # lint
uv run ruff format .                                                 # formato
uv run mypy src                                                      # tipos
uv build                                                             # paquete distribuible
uv add <nombre-del-paquete>                                          # añadir una dependencia (pregunta antes)
```

El destino por defecto es desarrollo. Ningún comando de este fichero escribe en producción.

## Mapa del repositorio

```text
src/<paquete>/
  extract/         una función por fuente: lee y devuelve los datos sin transformar
  transform/       funciones puras de tabla a tabla; aquí está toda la lógica
  load/            escritura en destino, por partición
  schemas/         esquemas de entrada y de salida: columnas, tipos, nulos
  pipelines/       composición de extract, transform y load; reciben la fecha de ejecución
sql/               consultas versionadas, una por fichero
tests/
  transform/       tests de lógica con tablas pequeñas en memoria
  data/            muestras de menos de cien filas, sintéticas o anonimizadas
notebooks/         exploración; el código de src/ no importa nada de aquí
data/              ficheros locales; fuera de git
```

## Convenciones

- Idempotencia: ejecutar dos veces un pipeline para la misma fecha deja el destino igual que ejecutarlo una. La carga sustituye la partición; no añade filas a ciegas.
- La fecha de ejecución es un parámetro. Dentro de `transform/` no se llama al reloj (`datetime.now()`, `date.today()`) ni se generan valores aleatorios sin semilla.
- `transform/` no hace entrada ni salida: recibe tablas y devuelve tablas. Leer y escribir es cosa de `extract/` y `load/`.
- Los datos se validan contra `schemas/` al entrar y antes de escribir. Una columna inesperada, un tipo distinto o un nulo donde no cabe detienen el pipeline; no se corrigen en silencio.
- Tipos explícitos al leer. Los identificadores y los códigos postales son texto, los importes son decimales y no flotantes, y las fechas se interpretan con formato declarado.
- Fechas y horas en UTC y con zona. La conversión a hora local se hace en la capa de presentación, no aquí.
- Sin bucles fila a fila (`iterrows`, `apply` con `axis=1`) sobre tablas completas. Filtra y selecciona columnas en origen en lugar de cargar la tabla entera.
- Todo cruce declara su cardinalidad y comprueba el número de filas antes y después. Un cruce que multiplica filas es un error, no un aviso.
- En pandas: asignación con `.loc`, sin encadenar indexados y sin `inplace=True`.
- SQL con parámetros enlazados, nunca con cadenas formateadas. Las consultas largas viven en `sql/`.
- El nombre, el tipo y el significado de una columna de salida son un contrato con quien la consume.
- La lógica vive en `src/`. Un notebook la importa y no al revés; no cambies lógica editando un `.ipynb`.
- Los logs cuentan filas y particiones. No imprimen filas con datos personales.

## Pruebas

- Cada función de `transform/` tiene tests con tablas construidas en el propio test: caso normal, tabla vacía, nulos, duplicados y un dato que llega tarde.
- Las muestras de `tests/data/` son sintéticas o están anonimizadas. No copies datos reales a un test.
- Las fuentes y el destino se sustituyen por ficheros locales o por una base de datos en contenedor. Ningún test se conecta a un entorno compartido.
- Un test de pipeline completo comprueba el esquema de salida, el número de filas y que una segunda ejecución no cambia el resultado.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(orders): deduplicate late events`.
- Los notebooks se suben sin salidas. Los ficheros de datos no se suben.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- La configuración de conexiones y de despliegue: <ruta-de-la-configuracion-de-conexiones>.
- `uv.lock` a mano: cambia solo a través de `uv add`.
- `.env` y cualquier fichero con credenciales.

Pregunta antes de:

- Ejecutar cualquier cosa contra producción, lanzar un reproceso histórico o una consulta que recorra una tabla completa de <almacen-de-datos>. Indica rango de fechas y coste estimado.
- Cambiar una columna de salida: nombre, tipo, unidad o significado.
- Ejecutar SQL que borre o modifique datos (`DELETE`, `UPDATE`, `TRUNCATE`, `DROP`).
- Añadir una dependencia o cambiar la planificación de un pipeline.

## Terminado significa

- `uv run ruff check .`, `uv run mypy src` y `uv run pytest` terminan sin errores.
- Has ejecutado el pipeline afectado en desarrollo dos veces para la misma fecha y el resultado no cambia.
- Si cambia una salida, su esquema en `schemas/` y su documentación en <catalogo-o-documentacion-de-datos> están actualizados.
- Has resumido qué has cambiado, cómo lo has probado, cuántas filas salen y qué queda pendiente.
