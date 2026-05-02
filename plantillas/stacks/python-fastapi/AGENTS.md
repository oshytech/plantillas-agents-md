<!--
Plantilla de AGENTS.md: API con Python y FastAPI. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. La plantilla supone uv, Ruff, mypy, pytest, SQLAlchemy y
   Alembic. Con Poetry o pip, cambia el prefijo de los comandos en todo el fichero.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-servicio>

<que-hace-la-api-en-una-frase>. API con Python <version-de-python>, FastAPI, Pydantic 2, SQLAlchemy 2 y <base-de-datos>.

## Comandos

```bash
uv sync                                                         # dependencias, en .venv
docker compose up -d                                            # base de datos local
uv run alembic upgrade head                                     # aplicar migraciones
uv run uvicorn app.main:app --reload                            # arrancar en http://localhost:8000
uv run pytest                                                   # todos los tests
uv run pytest tests/api/test_<recurso>.py::<nombre-del-test>    # un test
uv run pytest -x -k '<expresion>'                               # por nombre, parando en el primer fallo
uv run ruff check .                                             # lint
uv run ruff format .                                            # formato
uv run mypy app                                                 # tipos
uv run alembic revision --autogenerate -m '<descripcion>'       # crear una migración
docker build -t <nombre-de-la-imagen> .                         # imagen de despliegue
uv add <nombre-del-paquete>                                     # añadir una dependencia (pregunta antes)
```

Mientras trabajas, ejecuta solo el test afectado.

## Mapa del repositorio

```text
app/
  main.py              crea la aplicación, registra routers y manejadores de error; sin lógica
  api/                 un router por recurso: solo HTTP (validación, códigos, dependencias)
  schemas/             modelos Pydantic de entrada y de salida
  services/            casos de uso; no importan nada de FastAPI
  models/              modelos SQLAlchemy
  db/                  engine, sesión y dependencia que la entrega
  core/config.py       Settings: la única lectura de variables de entorno
alembic/versions/      migraciones
tests/
  api/                 tests de endpoints con el cliente de test
  services/            tests de lógica, sin HTTP
  conftest.py          fixtures: aplicación, cliente y sesión con rollback
pyproject.toml         dependencias y configuración de Ruff, mypy y pytest
```

## Convenciones

- API de Pydantic 2: `model_validate`, `model_dump`, `ConfigDict` y `field_validator`. No escribas `.dict()`, `.parse_obj()`, `class Config` ni `@validator`.
- Esquemas distintos para entrada y salida (`OrderCreate`, `OrderRead`). Todo endpoint declara su modelo de respuesta; un modelo SQLAlchemy no se devuelve tal cual.
- Las dependencias se declaran con `Annotated[Session, Depends(get_session)]`, con un alias de tipo si se repiten.
- Los accesos a base de datos son <sincronos-o-asincronos> en todo el proyecto. No mezcles: un endpoint `async def` no llama a un driver bloqueante, a `requests` ni a `time.sleep`.
- Estilo de SQLAlchemy 2: `select()` con `session.execute()` o `session.scalars()`, y modelos con `Mapped[]` y `mapped_column()`. No uses `session.query()`.
- Los servicios lanzan excepciones de dominio. Los manejadores registrados en `app/main.py` las convierten en respuesta HTTP; un servicio no importa `HTTPException`.
- La configuración sale de la clase `Settings` de `app/core/config.py`. Nada de `os.environ` fuera de ese fichero.
- El arranque y el cierre van en la función `lifespan`, no en `@app.on_event`.
- Códigos de estado explícitos: `status_code=201` al crear y `204` al borrar sin cuerpo.
- Fechas con zona: `datetime.now(timezone.utc)`. No uses `datetime.utcnow()` ni fechas sin zona.
- Anotaciones de tipo en toda función pública. Sin `Any` y sin `# type: ignore` que no explique el motivo en la misma línea.
- Una migración autogenerada se revisa a mano antes de darla por buena: Alembic no detecta bien renombrados ni cambios de tipo.

## Pruebas

- pytest. Los endpoints se prueban con el cliente de test de `tests/conftest.py`, sin levantar un servidor.
- Las dependencias se sustituyen con `app.dependency_overrides`, y el fixture las limpia al terminar.
- Cada test corre en una transacción que se deshace. Ningún test depende del orden ni de los datos de otro.
- Las llamadas HTTP salientes se interceptan con <libreria-de-mocks-http>. Ningún test sale a internet.
- Cada endpoint nuevo tiene al menos tres casos: petición correcta, entrada inválida (`422`) y falta de permisos.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(orders): reject empty cart`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- Las migraciones ya aplicadas de `alembic/versions/`. Un cambio de esquema es una revisión nueva, con una sola cabeza.
- `uv.lock` a mano: cambia solo a través de `uv add`. No uses `pip install`.
- `.env`, cualquier fichero con credenciales y <ruta-del-pipeline-de-ci>.

Pregunta antes de:

- Añadir una dependencia. Di cuál, para qué y por qué no basta con lo que hay.
- Cambiar el contrato de un endpoint publicado: ruta, campos o códigos de estado.
- Crear una migración que borre o renombre columnas o tablas.
- Tocar autenticación, autorización o CORS.

## Terminado significa

- `uv run ruff check .`, `uv run mypy app` y `uv run pytest` terminan sin errores.
- El cambio tiene tests y el esquema OpenAPI generado refleja el cambio.
- No quedan `print`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
