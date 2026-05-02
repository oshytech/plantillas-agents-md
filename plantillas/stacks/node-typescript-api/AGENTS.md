<!--
Plantilla de AGENTS.md: API HTTP con Node.js y TypeScript. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Los nombres de los scripts salen de tu package.json:
   si alguno no existe, cámbialo o bórralo. Con npm o yarn, cambia pnpm en todo el fichero.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-servicio>

<que-hace-la-api-en-una-frase>. API HTTP con Node.js <version-de-node>, TypeScript en modo estricto, <framework-http> y <base-de-datos>.

## Comandos

```bash
pnpm install                                  # dependencias
docker compose up -d                          # base de datos local
pnpm db:migrate                               # aplicar migraciones pendientes
pnpm dev                                      # arrancar con recarga en http://localhost:3000
pnpm test                                     # todos los tests (Vitest)
pnpm vitest run src/modules/<recurso>/<recurso>.service.test.ts   # un fichero
pnpm vitest run -t '<nombre-del-test>'        # un test por nombre
pnpm typecheck                                # tsc --noEmit
pnpm lint                                     # ESLint
pnpm format                                   # Prettier
pnpm build                                    # compilar a dist/
pnpm add <nombre-del-paquete>                 # añadir una dependencia (pregunta antes)
```

Mientras trabajas, ejecuta solo el fichero de test afectado.

## Mapa del repositorio

```text
src/
  server.ts              arranque: carga la configuración y escucha
  app.ts                 construye la aplicación sin escuchar; la usan los tests
  config/env.ts          única lectura de process.env, validada al arrancar
  modules/<recurso>/
    <recurso>.routes.ts        rutas, validación de entrada y códigos de estado
    <recurso>.service.ts       lógica de negocio; no conoce la petición ni la respuesta
    <recurso>.repository.ts    acceso a datos
    <recurso>.schemas.ts       esquemas de entrada y salida
    <recurso>.service.test.ts  tests unitarios, junto al código
  shared/                errores, logger y middleware comunes
test/                    tests de integración y utilidades de test
migrations/              migraciones de base de datos
dist/                    generado por el build; no se edita
```

Las rutas llaman a servicios y los servicios a repositorios. Un repositorio no importa de un servicio ni un servicio de una ruta.

## Convenciones

- Sin `any`, sin `as` para callar al compilador, sin `!` de aserción y sin `@ts-ignore`. Lo que llega de fuera es `unknown` hasta que un esquema lo valida.
- La entrada se valida en la ruta con <libreria-de-validacion>. Los tipos se derivan del esquema; no escribas una interfaz paralela a mano.
- `process.env` solo se lee en `src/config/env.ts`. Una variable nueva se añade allí, a su esquema y a `.env.example`.
- No cambies `type` en `package.json` ni `module` y `moduleResolution` en `tsconfig.json`. Importa como lo hacen los ficheros vecinos, con o sin extensión `.js`.
- Los módulos de Node se importan con prefijo: `node:fs/promises`, `node:crypto`.
- Toda promesa se espera con `await` o se devuelve. Las operaciones independientes van con `Promise.all`, no con `await` dentro de un bucle.
- Los servicios lanzan los errores tipados de `src/shared/errors.ts`. El manejador central los convierte en respuesta HTTP: una ruta no construye respuestas de error a mano ni devuelve `err.message`.
- Un handler `async` propaga sus errores igual que los que ya existen en `src/modules/`. No añadas un `try/catch` que capture y siga adelante.
- Códigos de estado: `201` al crear, `204` al borrar sin cuerpo, `404` si el recurso no existe para quien pregunta. Para errores de validación usa el código que ya devuelven las rutas vecinas.
- Logs con el logger de `src/shared/logger.ts` y campos estructurados. Sin `console.log` y sin tokens, contraseñas ni datos personales.
- SQL siempre parametrizado. Una operación que escribe en varias tablas va en una transacción abierta en el servicio.
- Fechas en UTC y en ISO 8601 en toda la API.

## Pruebas

- Tests unitarios junto al código (`*.test.ts`), sin base de datos ni red.
- Tests de integración en `test/`: construyen la aplicación desde `src/app.ts` y hacen peticiones en memoria, sin abrir puertos, contra una base de datos de test que se limpia entre casos.
- Las llamadas HTTP salientes se interceptan con <libreria-de-mocks-http>. Ningún test sale a internet.
- El tiempo se controla con los temporizadores falsos de Vitest, no con esperas reales.
- Cada endpoint nuevo tiene al menos tres casos: petición correcta, entrada inválida y falta de permisos.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(orders): reject empty cart`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- Las migraciones ya aplicadas de `migrations/`. Un cambio de esquema es una migración nueva.
- `pnpm-lock.yaml` a mano: cambia solo a través de `pnpm add`.
- `.env`, cualquier fichero con credenciales y `dist/`.
- <ruta-del-pipeline-de-ci-y-del-despliegue>.

Pregunta antes de:

- Añadir una dependencia. Di cuál, para qué y por qué no basta con lo que hay.
- Cambiar el contrato de un endpoint publicado: ruta, campos o códigos de estado.
- Crear una migración que borre o renombre columnas o tablas.
- Tocar autenticación, autorización, CORS o límites de peticiones.

## Terminado significa

- `pnpm typecheck`, `pnpm lint` y `pnpm test` terminan sin errores.
- El cambio tiene tests y, si cambia la API, su documentación está actualizada en <ubicacion-de-la-documentacion-de-la-api>.
- No quedan `console.log`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
