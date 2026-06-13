<!-- Bloque reutilizable. Copia una de las dos variantes a tu AGENTS.md y sustituye cada marcador con la forma <descripcion-en-minusculas>. OshyTech, https://oshy.tech -->
# Bloque: git y pull requests

## Cuándo incluirla

Cuando el flujo del equipo tiene reglas propias: formato de commits, nombres de rama, quién hace push. Y siempre que quieras dejar claro si el agente puede o no hacer commit por su cuenta, que es la pregunta que más conviene responder por escrito.

La variante breve basta si el agente solo prepara cambios y tú haces el commit. Usa la detallada si le dejas crear commits y pull requests.

## Variante breve

````markdown
## Git

- No hagas commit, `git push` ni abras una pull request sin que te lo pidan.
- Rama desde `<rama-principal>`: `<prefijo-de-rama>/<descripcion-corta>`.
- Mensajes de commit en formato <formato-de-commits>.
````

## Variante detallada

````markdown
## Git y pull requests

Ramas:

- Parte siempre de `<rama-principal>` actualizada. Nombre: `<prefijo-de-rama>/<descripcion-corta>`.
- No trabajes sobre `<rama-principal>` ni sobre ramas de otra persona.

Commits:

- Un commit, un cambio lógico. Los cambios de formato o los renombrados van en un commit aparte del cambio de comportamiento.
- Formato <formato-de-commits>, en <idioma-de-los-commits>. Ejemplo: `<ejemplo-de-mensaje-de-commit>`.
- El mensaje dice qué cambia y por qué, no qué ficheros se han tocado.
- Antes de hacer commit, los comandos de comprobación pasan.

Pull requests:

- Título con el mismo formato que los commits.
- La descripción sigue `<ruta-de-la-plantilla-de-pull-request>`: qué cambia, por qué, cómo se ha probado y qué queda fuera.
- Una pull request resuelve una cosa. Si has encontrado otro problema por el camino, anótalo; no lo arregles en la misma.

Lo que no se hace:

- Sin `git push --force` ni reescritura de historia en ramas compartidas.
- Sin saltarse los hooks con la opción de no verificar.
- Sin hacer commit de ficheros generados, de `.env` ni de salidas de build.
````

## Al adaptarla

- Decide primero la respuesta a «¿puede hacer commit?» y escríbela en la primera viñeta.
- Si usas una convención de commits, pon un ejemplo real del repositorio en lugar del marcador.
- Lo que deba impedirse siempre, como el push forzado a la rama principal, se protege en el servidor de git además de escribirlo aquí.
