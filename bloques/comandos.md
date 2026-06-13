<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: comandos

## Cuándo incluirla

Siempre. Es la sección que más rinde: el agente ejecuta, y un comando exacto le ahorra adivinarlo a partir del build y de la integración continua. Va al principio del fichero, justo después de la descripción.

Usa la variante breve en un proyecto con un solo paquete y pocas tareas. Usa la detallada cuando haya servicios locales que levantar, varios tipos de test o tareas que el agente no deba lanzar.

## Variante breve

````markdown
## Comandos

```bash
<comando-para-instalar-dependencias>
<comando-para-arrancar-en-local>
<comando-para-todos-los-tests>
<comando-para-un-solo-test>          # el que usas mientras trabajas
<comando-de-lint-y-formato>
```
````

## Variante detallada

````markdown
## Comandos

```bash
# Preparar
<comando-para-instalar-dependencias>
<comando-para-levantar-servicios-locales>     # base de datos, colas
<comando-para-aplicar-migraciones>

# Trabajar
<comando-para-arrancar-en-local>              # queda en <url-local>
<comando-para-un-solo-test>                   # el que usas mientras trabajas
<comando-para-un-test-por-nombre>

# Comprobar antes de terminar
<comando-para-todos-los-tests>                # tarda <duracion-aproximada>
<comando-de-lint>
<comando-de-formato>
<comando-de-comprobacion-de-tipos>
<comando-de-build>
```

- Mientras trabajas, lanza solo el test afectado. La suite completa, al final.
- Si un comando falla por el entorno y no por tu cambio, para y dilo. No intentes arreglar el entorno.
- No lances <comandos-que-el-agente-no-debe-ejecutar>.
````

## Al adaptarla

- Ejecuta cada comando antes de escribirlo. Uno que falla hace perder más turnos que uno que falta.
- El comando de un solo test es obligatorio en las dos variantes.
- En un fichero ya relleno, sustituye el marcador del test por un ejemplo real del repositorio: el agente generaliza mejor desde un caso que desde un hueco.
