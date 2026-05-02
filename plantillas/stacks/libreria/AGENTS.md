<!--
Plantilla de AGENTS.md: librería publicada, con API pública y versionado semántico.
OshyTech, https://oshy.tech

Los comandos y el mapa son los de una librería de TypeScript publicada en npm, con
Changesets para las versiones. Las secciones de API pública, compatibilidad y versionado
valen para cualquier lenguaje: si tu librería es de otro ecosistema, cambia los comandos
y los nombres de fichero y conserva las reglas.

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Los nombres de los scripts salen de tu package.json.
3. Borra las reglas que no apliquen a tu librería y este comentario.
-->
# <nombre-de-la-libreria>

<que-resuelve-la-libreria-en-una-frase>. Librería de TypeScript publicada en npm como `<nombre-del-paquete-publicado>`, para <entornos-soportados> y Node.js <version-minima-de-node> o posterior.

## Comandos

```bash
pnpm install                                   # dependencias
pnpm build                                     # genera dist/ con los formatos y los tipos publicados
pnpm test                                      # todos los tests (Vitest)
pnpm vitest run test/<nombre-del-fichero>.test.ts   # un fichero
pnpm vitest run -t '<nombre-del-test>'         # un test por nombre
pnpm typecheck                                 # tipos, incluidos los tests de tipos
pnpm lint                                      # ESLint
pnpm format                                    # Prettier
pnpm changeset                                 # declarar el cambio y su tipo: patch, minor o major
pnpm pack --dry-run                            # lista lo que se publicaría, sin publicar
```

## Mapa del repositorio

```text
src/
  index.ts           la puerta de la API pública: solo reexporta
  internal/          detalles de implementación; nada de aquí se exporta
test/                tests contra la API pública y tests de tipos
examples/            ejemplos que se compilan en la integración continua
dist/                generado por el build; no se edita ni se versiona
.changeset/          un fichero por cambio pendiente de publicar
CHANGELOG.md         lo genera Changesets
package.json         exports, types, files, engines y peerDependencies: el contrato de empaquetado
```

## API pública

- La API pública es lo que exporta `src/index.ts` y lo que declara el campo `exports` de `package.json`. Todo lo demás es interno y puede cambiar.
- Cada exportación nueva es un compromiso de mantenimiento. No exportes nada por si alguien lo necesita, ni uses `export *` sobre un módulo interno.
- Las funciones públicas declaran su tipo de retorno. En una firma pública no aparecen `any` ni tipos de `src/internal/`.
- Los errores que puede recibir quien usa la librería son clases exportadas con un campo `code` estable. El texto del mensaje no forma parte del contrato; el `code`, sí.
- Importar la librería no tiene efectos: sin entrada ni salida, sin tocar globales y sin registrar nada al cargar el módulo.
- Cada símbolo público lleva un comentario TSDoc con un ejemplo de uso.

## Compatibilidad y versionado

Es un cambio incompatible, y por tanto una versión `major`, cualquiera de estos:

- Quitar o renombrar una exportación, o cambiar una ruta del campo `exports`.
- Cambiar el orden o el tipo de los parámetros, hacer obligatorio uno opcional o aceptar menos valores que antes.
- Cambiar lo que devuelve una función: tipo, forma o valores posibles.
- Cambiar un valor por defecto, o el tipo o el `code` de un error.
- Subir la versión mínima de Node.js o de TypeScript, o estrechar el rango de una `peerDependency`.
- Cambiar el formato de módulo que se publica.

Reglas:

- Si la tarea parece exigir un cambio incompatible, para y pregunta. Casi siempre hay una vía compatible: un parámetro opcional nuevo o una función nueva junto a la antigua.
- Para retirar algo, primero se marca con `@deprecated` y se indica el reemplazo. Se elimina en la siguiente `major`, no antes.
- Todo cambio que note quien usa la librería lleva un fichero de Changesets: `patch` para un arreglo, `minor` para algo nuevo y compatible.
- El campo `version` de `package.json` y `CHANGELOG.md` los escribe la herramienta de versiones.

## Convenciones

- Una dependencia de ejecución es un coste para quien instala la librería. Lo que aporta el proyecto consumidor va en `peerDependencies` con un rango amplio, y las herramientas, en `devDependencies`.
- El código solo usa API disponibles en todos los entornos soportados. Nada exclusivo de Node.js si la librería declara soporte de navegador.
- La sintaxis y las API del lenguaje se limitan a lo que admite la versión mínima declarada en `engines`.
- La forma en que se empaqueta la define <fichero-de-configuracion-del-build>. Los ficheros generados no se corrigen a mano.

## Pruebas

- Los tests importan desde `src/index.ts`, como lo haría un consumidor. No se prueban módulos de `src/internal/` por separado.
- Los tipos públicos tienen tests de tipos con <herramienta-de-tests-de-tipos>: un cambio que rompe a quien compila contra la librería tiene que romper un test.
- Los ejemplos de `examples/` y los del README compilan. Si cambias una firma, actualízalos.
- La integración continua ejecuta los tests en <versiones-de-node-soportadas>. No uses nada que falle en la más antigua.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(parser): accept empty input`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `CHANGELOG.md`, el campo `version` y el directorio `dist/`.
- `pnpm-lock.yaml` a mano ni <ruta-del-pipeline-de-publicacion>.

Pregunta antes de:

- Cualquier cambio de la lista de cambios incompatibles.
- Añadir una entrada a `dependencies` o a `peerDependencies`.
- Cambiar los campos `exports`, `types`, `files` o `engines` de `package.json`.

No publiques nunca desde tu máquina: ni `npm publish` ni `pnpm publish`. Publica la integración continua.

## Terminado significa

- `pnpm typecheck`, `pnpm lint`, `pnpm test` y `pnpm build` terminan sin errores.
- `pnpm pack --dry-run` lista solo lo que debe publicarse.
- Si el cambio se nota desde fuera, hay un fichero nuevo en `.changeset/` y la documentación del símbolo está actualizada.
- Has resumido qué has cambiado, si afecta a la API pública, cómo lo has probado y qué queda pendiente.
