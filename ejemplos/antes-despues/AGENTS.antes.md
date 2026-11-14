# Gestor de reservas

Eres un ingeniero de software sénior experto en Python y FastAPI. Tu misión es ayudar al equipo a escribir código limpio, mantenible y de alta calidad siguiendo siempre las buenas prácticas.

## Sobre el proyecto

Este proyecto nació como un script para gestionar las reservas de las salas de la oficina y con el tiempo fue creciendo hasta convertirse en una API. Al principio usaba Flask y luego se migró a FastAPI. Usamos Python, FastAPI, SQLAlchemy, Pydantic, Alembic, pytest, Ruff, Docker y PostgreSQL. La arquitectura es por capas.

@docs/arquitectura.md
@docs/api.md

## Cómo trabajar

Para instalar las dependencias usa `pip install -r requirements.txt` y luego arranca con `uvicorn app.main:app --reload`. Los tests se lanzan con `pytest tests/` y hay que pasarlos siempre que sea posible antes de subir cambios.

IMPORTANTE: NUNCA subas código sin tests!!!
IMPORTANTE: SIEMPRE usa type hints.
MUY IMPORTANTE: NO TOQUES LA BASE DE DATOS DE PRODUCCIÓN.

Para reiniciar la base de datos local ejecuta C:\proyectos\reservas\scripts\reset_db.bat y usa esta configuración:

DATABASE_URL=postgresql://reservas:reservas2024@localhost:5432/reservas

## Estilo

- Usa 4 espacios para indentar, nunca tabuladores.
- Líneas de 88 caracteres como máximo.
- Comillas dobles para las cadenas.
- Los imports van ordenados: primero la biblioteca estándar, luego terceros y luego los propios.
- Maneja los errores adecuadamente.
- Ten cuidado con el rendimiento de las consultas.
- Los endpoints deben devolver los códigos de estado correctos.
- Maneja los errores adecuadamente.

## Notas

- TODO: documentar el despliegue.
- Los modelos están en `app/models.py`.
- Si tienes dudas, usa el sentido común.
