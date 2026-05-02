<!--
Plantilla de AGENTS.md: aplicación React con Vite y TypeScript. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Los nombres de los scripts salen de tu package.json:
   si alguno no existe, cámbialo o bórralo. Con npm o yarn, cambia pnpm en todo el fichero.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-de-la-aplicacion>

<que-hace-la-aplicacion-y-para-quien>. Aplicación de una sola página con React <version-de-react>, TypeScript en modo estricto y Vite, que consume <api-de-la-que-depende>.

## Comandos

```bash
pnpm install                                   # dependencias
pnpm dev                                       # servidor de desarrollo en http://localhost:5173
pnpm test                                      # todos los tests (Vitest)
pnpm vitest run src/features/<funcionalidad>/<componente>.test.tsx   # un fichero
pnpm vitest run -t '<nombre-del-test>'         # un test por nombre
pnpm typecheck                                 # tipos, sin generar ficheros
pnpm lint                                      # ESLint
pnpm format                                    # Prettier
pnpm build                                     # comprobación de tipos y build de producción en dist/
pnpm preview                                   # servir el build en local
pnpm add <nombre-del-paquete>                  # añadir una dependencia (pregunta antes)
```

Mientras trabajas, ejecuta solo el fichero de test afectado.

## Mapa del repositorio

```text
index.html               entrada de Vite
src/
  main.tsx               monta la aplicación: proveedores y router
  app/                   rutas, layout general y proveedores
  features/<funcionalidad>/   componentes, hooks, llamadas a la API y tests de una funcionalidad
  components/            componentes compartidos, sin lógica de negocio
  lib/                   cliente HTTP, utilidades y configuración
  styles/                estilos globales y variables de diseño
public/                  ficheros estáticos que se sirven tal cual
vite.config.ts
```

Una funcionalidad no importa de otra funcionalidad. Lo que comparten dos sube a `src/components/` o a `src/lib/`.

## Convenciones

- Componentes de función con props tipadas. Sin clases, sin `any` y sin `as` para callar al compilador.
- No derives estado con `useEffect`: lo que se calcula a partir de props o de otro estado se calcula durante el render. `useEffect` queda para sincronizar con algo externo a React.
- Los datos del servidor se piden con <libreria-de-datos-remotos>, no con `fetch` dentro de un `useEffect`. Su caché es la fuente de verdad; no los copies a un `useState`.
- Estado local con `useState`. El estado global de <libreria-de-estado-global> es solo para lo que usan pantallas sin relación entre sí.
- Las listas usan como `key` un identificador estable del dato, no el índice.
- No añadas `useMemo` ni `useCallback` por rutina. Solo cuando lo exija una dependencia de un efecto o un componente memoizado.
- En el cliente solo existen las variables `import.meta.env.VITE_*`, y son públicas: acaban en el JavaScript que descarga el navegador. Ningún secreto va ahí.
- Imports con el alias `@/` hacia `src/`. Sin cadenas de `../../..`.
- Elementos semánticos: un `button` para una acción y un enlace para navegar, nunca un `div` con `onClick`. Todo campo de formulario tiene su `label` y toda imagen su `alt`.
- Estilos con <solucion-de-estilos>. No introduzcas una segunda forma de dar estilo ni valores de color o espaciado sueltos.
- Toda vista que carga datos resuelve cuatro estados: cargando, error, vacío y con datos.
- Las pantallas se cargan con `lazy` en el router. No uses `dangerouslySetInnerHTML`.

## Pruebas

- Vitest con Testing Library. Un test hace lo que haría una persona y comprueba lo que vería.
- Los elementos se buscan por rol o por etiqueta (`getByRole`, `getByLabelText`), no por clase CSS ni por `data-testid`.
- Las interacciones se hacen con `userEvent` y `await`, no con `fireEvent`.
- La red se simula con <libreria-de-mocks-http> a nivel de petición. No simules el cliente HTTP ni los hooks de datos.
- Sin tests de instantánea de componentes enteros.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(cart): keep quantity after reload`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- `pnpm-lock.yaml` a mano: cambia solo a través de `pnpm add`.
- `dist/`, `.env` y cualquier fichero `.env.*` con valores reales.
- El código generado a partir de la API en <directorio-del-cliente-generado>: se regenera, no se edita.
- <ruta-del-pipeline-de-ci-y-del-despliegue>.

Pregunta antes de:

- Añadir una dependencia. Di cuál, para qué y cuánto pesa en el build.
- Cambiar `vite.config.ts`, `tsconfig.json` o la configuración de ESLint.
- Cambiar rutas públicas de la aplicación o el contrato con la API.
- Añadir estado global nuevo o una librería de componentes.

## Terminado significa

- `pnpm typecheck`, `pnpm lint`, `pnpm test` y `pnpm build` terminan sin errores.
- Has probado el cambio en el navegador con `pnpm dev`, incluidos teclado y estado de error.
- No quedan `console.log`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
