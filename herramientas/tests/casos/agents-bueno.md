# API de pedidos

Servicio HTTP que gestiona los pedidos de una tienda en línea. Node.js 22, TypeScript, Fastify y PostgreSQL.

## Comandos

```bash
pnpm install                                                # dependencias
pnpm dev                                                    # arranca en http://localhost:3000
pnpm test                                                   # todos los tests
pnpm vitest run src/modules/orders/orders.service.test.ts   # un fichero
pnpm lint                                                   # ESLint
pnpm typecheck                                              # tipos
pnpm build                                                  # compila a dist/
```

## Mapa del repositorio

- `src/modules/`: un directorio por recurso, con rutas, servicio y repositorio.
- `src/shared/`: errores, logger y middleware.
- `migrations/`: migraciones SQL; las aplicadas no se editan.

## Convenciones

- La entrada se valida en la ruta con el esquema del módulo.
- Los servicios lanzan los errores de `src/shared/errors.ts`; no construyen respuestas HTTP.
- Los importes son enteros en céntimos, nunca decimales.

## Pruebas

- Tests unitarios junto al código, sin red ni base de datos.
- Un bug corregido lleva el test que lo reproduce.

## Límites

- No toques las migraciones ya aplicadas ni `pnpm-lock.yaml` a mano.
- Pregunta antes de añadir una dependencia o cambiar el contrato de un endpoint.
- No hagas `git push` sin que te lo pidan.
- Antes de terminar, `pnpm typecheck`, `pnpm lint` y `pnpm test` pasan sin errores.
