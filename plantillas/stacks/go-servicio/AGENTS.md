<!--
Plantilla de AGENTS.md: servicio en Go. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Si no usas golangci-lint o la etiqueta de build
   integration, cambia o borra esas líneas.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-servicio>

<que-hace-el-servicio-en-una-frase>. Servicio en Go <version-de-go> con <router-o-framework-http> y <base-de-datos>.

## Comandos

```bash
go mod download                                             # dependencias
docker compose up -d                                        # base de datos y dependencias locales
go run ./cmd/<nombre-del-binario>                           # arrancar en http://localhost:8080
go build ./...                                              # compilar todo
go test ./...                                               # tests unitarios
go test ./internal/<paquete>/ -run '<nombre-del-test>' -v   # un test
go test -race ./...                                         # con detector de carreras
go test -tags=integration ./...                             # tests de integración
gofmt -l .                                                  # ficheros sin formatear; no debe imprimir nada
gofmt -w .                                                  # formatear
go vet ./...                                                # comprobaciones del compilador
golangci-lint run                                           # lint
go mod tidy                                                 # tras cambiar dependencias
go generate ./...                                           # regenerar el código generado
```

## Mapa del repositorio

```text
cmd/<nombre-del-binario>/main.go   solo cableado: configuración, dependencias y arranque
internal/                          todo el código del servicio; no se importa desde fuera
  <dominio>/                       un paquete por área (order, billing): tipos, servicio y tests
  httpapi/                         handlers, rutas y middleware; traduce HTTP a llamadas al dominio
  storage/                         acceso a datos: implementa las interfaces que define el dominio
  config/                          lectura y validación de la configuración
migrations/                        migraciones SQL
api/                               contrato publicado: OpenAPI o ficheros .proto
```

`httpapi` y `storage` importan paquetes de dominio. Un paquete de dominio no importa ninguno de los dos.

## Convenciones

- Un error se envuelve con contexto al subir: `fmt.Errorf("load order %s: %w", id, err)`. Se compara con `errors.Is` o `errors.As`, nunca por el texto.
- Un error se trata una vez: o se devuelve o se registra en el log, no las dos cosas.
- Sin `panic` fuera de `main` y de la inicialización. Un fallo esperado es un `error`.
- `context.Context` es el primer parámetro de toda función que hace entrada o salida. No se guarda en un struct y dentro de un handler se usa el de la petición, no `context.Background()`.
- Las interfaces se declaran en el paquete que las consume y son pequeñas. Los constructores devuelven tipos concretos. No crees una interfaz para una sola implementación.
- Sin estado global ni `init()` para cablear. Las dependencias entran por un constructor `New`.
- Toda goroutine tiene una condición de salida: cancelación del contexto o cierre de un canal. Para grupos, `errgroup`.
- Nombres de paquete cortos, en minúsculas y sin guiones bajos. Nada de `util`, `common` ni `helpers`.
- SQL con parámetros, nunca con `fmt.Sprintf`. Todo `rows` y todo `resp.Body` se cierra con `defer`.
- El servidor HTTP y los clientes salientes declaran sus tiempos de espera. No uses `http.DefaultClient`.
- Logs con <logger-del-proyecto> y campos estructurados. Sin `fmt.Println` y sin datos personales.
- El código generado (`*.pb.go`, mocks y ficheros con la cabecera `Code generated`) no se edita: se regenera.
- Si el formateador y tú no estáis de acuerdo, gana `gofmt`.

## Pruebas

- Tests en tabla con `t.Run` y un nombre por caso. Las funciones auxiliares llaman a `t.Helper()`.
- Usa el paquete `testing` y la librería de aserciones que ya esté en `go.mod`. No añadas otra.
- El test vive junto al código, en `<fichero>_test.go`. Los datos de prueba, en `testdata/`.
- Los tests de integración llevan la etiqueta `//go:build integration` y usan una base de datos real en contenedor.
- Nada de `time.Sleep` para sincronizar: usa canales, `sync.WaitGroup` o un reloj inyectado.
- Los handlers se prueban con `httptest`, sin abrir puertos.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(order): return 404 for unknown id`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- Las migraciones ya aplicadas de `migrations/`. Un cambio de esquema es una migración nueva.
- El código generado ni `go.sum` a mano.
- <ruta-del-pipeline-de-ci-y-del-despliegue> y cualquier fichero con credenciales.

Pregunta antes de:

- Añadir una dependencia a `go.mod`. La biblioteca estándar es la primera opción.
- Dejar una directiva `replace` en `go.mod` o subir la versión de Go.
- Cambiar el contrato publicado en `api/`.
- Crear una migración que borre o renombre columnas o tablas.

## Terminado significa

- `go build ./...`, `go vet ./...`, `golangci-lint run` y `go test -race ./...` terminan sin errores.
- `gofmt -l .` no imprime nada y `go mod tidy` no cambia ningún fichero.
- El cambio tiene tests y no quedan trazas de depuración ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
