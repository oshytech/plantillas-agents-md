# Gestor de reservas

API que gestiona las reservas de salas de la oficina. Python 3.12, FastAPI, SQLAlchemy 2 y PostgreSQL.

## Comandos

```bash
pip install -r requirements.txt -r requirements-dev.txt   # dependencias
docker compose up -d db                                    # base de datos local
alembic upgrade head                                       # aplicar migraciones
uvicorn app.main:app --reload                              # arrancar en http://localhost:8000
pytest                                                     # todos los tests
pytest tests/test_reservas.py::test_no_permite_solapes     # un test
ruff check .                                               # lint
ruff format .                                              # formato
python scripts/reset_db.py                                 # vaciar y recrear la base de datos local
```

## Mapa del repositorio

- `app/api/`: un router por recurso. Solo HTTP: validación, códigos de estado y dependencias.
- `app/services/`: reglas de negocio. No importa nada de FastAPI.
- `app/models/`: modelos SQLAlchemy.
- `alembic/versions/`: migraciones. Las aplicadas no se editan.
- `tests/`: un fichero por recurso, con la base de datos de test de `tests/conftest.py`.

## Convenciones

- Una reserva no puede solaparse con otra de la misma sala. La comprobación vive en `app/services/reservas.py` y ninguna otra parte del código crea reservas.
- Las horas se guardan en UTC y con zona. La conversión a la hora de la oficina se hace en el cliente.
- Los servicios lanzan las excepciones de `app/errors.py`. Los manejadores de `app/main.py` las convierten en respuesta HTTP.
- Todo endpoint declara su modelo de respuesta y su código de estado: `201` al crear y `204` al cancelar.
- Las funciones públicas llevan anotaciones de tipo.
- El formato lo aplica Ruff. No lo corrijas a mano.

## Pruebas

- Cada endpoint nuevo tiene tres casos: petición correcta, entrada inválida y usuario sin permiso.
- Cada test corre en una transacción que se deshace al terminar.
- Un bug corregido lleva el test que lo reproduce.

## Límites

- La configuración se lee de variables de entorno. La lista está en `.env.example`; no leas ni escribas `.env`.
- No ejecutes nada contra una base de datos que no sea la local.
- No edites las migraciones aplicadas. Un cambio de esquema es una revisión nueva de Alembic.
- Pregunta antes de añadir una dependencia o de cambiar la ruta o los campos de un endpoint.
- Antes de cambiar un endpoint, lee `docs/api.md`. Antes de crear un módulo, lee `docs/arquitectura.md`.

## Terminado significa

- `ruff check .` y `pytest` terminan sin errores.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
