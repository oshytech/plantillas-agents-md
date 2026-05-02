<!--
Plantilla de AGENTS.md: servicio Spring Boot con Kotlin y Gradle. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Las tareas de ktlint y detekt dependen de los plugins
   que tengas aplicados: ajusta los nombres o borra las líneas.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-servicio>

<que-hace-el-servicio-en-una-frase>. Servicio Spring Boot <version-de-spring-boot> con Kotlin <version-de-kotlin> sobre JVM <version-de-java>, Gradle con Kotlin DSL y <base-de-datos>.

## Comandos

```bash
docker compose up -d                                         # base de datos y dependencias locales
./gradlew assemble                                           # descargar dependencias, compilar y empaquetar
./gradlew bootRun --args='--spring.profiles.active=local'    # arrancar en http://localhost:8080
./gradlew test                                               # todos los tests
./gradlew test --tests '*<clase-de-test>'                    # una clase
./gradlew test --tests '*<clase-de-test>.<nombre-del-test>'  # un test
./gradlew ktlintFormat                                       # formatear
./gradlew ktlintCheck detekt                                 # formato y análisis estático, sin modificar
./gradlew check                                              # todo: tests, ktlint y detekt
./gradlew bootJar                                            # jar ejecutable
```

Mientras trabajas, ejecuta solo la clase de test afectada.

## Mapa del repositorio

```text
src/main/kotlin/<paquete-base>/
  <modulo>/                un paquete por área de negocio
    api/                   controladores, DTO y funciones de mapeo a DTO
    application/           casos de uso; aquí se abren las transacciones
    domain/                modelo y reglas de negocio; sin anotaciones de Spring Web
    infrastructure/        repositorios, clientes HTTP, mensajería
  config/                  @Configuration y @ConfigurationProperties
src/main/resources/
  application.yml          configuración común; por perfil en application-<perfil>.yml
  db/migration/            migraciones Flyway: V<numero>__<descripcion>.sql
src/test/kotlin/           mismos paquetes que main
gradle/libs.versions.toml  catálogo de versiones: la única fuente de versiones
build.gradle.kts
```

## Convenciones

- Inyección por constructor primario con `val`. Nada de `@Autowired lateinit var`.
- Las clases de Spring se abren con el plugin `kotlin("plugin.spring")` y las entidades reciben su constructor vacío con `kotlin("plugin.jpa")`. No añadas `open` a mano ni quites esos plugins.
- Las entidades JPA son clases normales, no `data class`: el `equals`, el `hashCode` y el `copy` generados fallan con proxies perezosos y con identificadores generados. Los DTO sí son `data class`.
- Sin `!!`. Un valor que puede faltar se declara anulable y se resuelve con `?:`, con `requireNotNull` y un mensaje, o con un error de dominio. `lateinit` solo en tests.
- Las anotaciones de validación sobre propiedades del constructor llevan destino explícito: `@field:NotBlank`, no `@NotBlank`. Sin el destino pueden quedarse en el parámetro y la validación no se ejecuta.
- No quites `jackson-module-kotlin`: sin él Jackson no sabe construir una `data class`. En un DTO de entrada, lo obligatorio se declara no anulable y sin valor por defecto.
- `@ConfigurationProperties` sobre una `data class` con `val`. No disperses `@Value`.
- El proyecto usa <spring-mvc-o-webflux-con-corrutinas>. No mezcles modelos: en MVC no introduzcas `suspend`, `Flow` ni `Mono`; en WebFlux no llames a código bloqueante ni uses `runBlocking` fuera de los tests.
- `@Transactional` va en `application`. Una llamada a un método transaccional desde la misma clase no pasa por el proxy y no abre transacción.
- `val` por defecto, colecciones de solo lectura en las firmas públicas y `when` exhaustivo sobre una `sealed interface` cuando un resultado tiene varios casos.
- El mapeo entre entidad y DTO es una función de extensión junto al DTO (`fun Order.toResponse()`). No añadas una librería de mapeo.
- Las versiones de dependencias y plugins viven en `gradle/libs.versions.toml`. `build.gradle.kts` las referencia por alias y no contiene números de versión.
- El esquema solo cambia con una migración nueva en `src/main/resources/db/migration/`.

## Pruebas

- JUnit 5 con <libreria-de-mocks-del-proyecto>. Usa la que ya está en `build.gradle.kts`; no añadas otra.
- Los nombres de test son frases entre comillas invertidas que describen el comportamiento esperado.
- Los tests de `domain` y `application` no levantan Spring. Los controladores se prueban con el slice web del proyecto y los repositorios contra la base de datos real en Testcontainers, no contra H2.
- `@SpringBootTest` solo para flujos completos, reutilizando <clase-base-de-tests-de-integracion>.
- Con corrutinas, los tests usan `runTest`. Sin `Thread.sleep` ni esperas fijas.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(orders): reject orders without lines`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- Las migraciones ya aplicadas. Un cambio de esquema es un fichero `V<numero>__<descripcion>.sql` nuevo.
- `gradlew`, `gradle/wrapper/` y <ruta-del-pipeline-de-ci>.
- `application-prod.yml` y cualquier fichero con credenciales.

Pregunta antes de:

- Añadir o actualizar una dependencia o un plugin en el catálogo de versiones.
- Cambiar el contrato de un endpoint publicado: ruta, campos o códigos de estado.
- Crear una migración que borre o renombre columnas o tablas.
- Cambiar opciones del compilador de Kotlin o la configuración de seguridad.

## Terminado significa

- `./gradlew check` termina sin errores.
- El cambio tiene tests y, si cambia la API, su documentación está actualizada en <ubicacion-de-la-documentacion-de-la-api>.
- No quedan `println`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
