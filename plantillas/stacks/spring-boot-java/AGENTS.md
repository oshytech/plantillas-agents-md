<!--
Plantilla de AGENTS.md: servicio Spring Boot con Java y Maven. OshyTech, https://oshy.tech

Antes de usarla:
1. Sustituye cada marcador con la forma <descripcion-en-minusculas> por el dato real.
2. Ejecuta cada comando una vez. Si no usas Spotless o Checkstyle, pon tu herramienta
   o borra la línea. Con Gradle, cambia los comandos por las tareas equivalentes.
3. Borra las reglas que no apliquen a tu proyecto y este comentario.
-->
# <nombre-del-servicio>

<que-hace-el-servicio-en-una-frase>. Servicio Spring Boot <version-de-spring-boot> sobre Java <version-de-java>, con Maven, <base-de-datos> y migraciones Flyway.

## Comandos

```bash
docker compose up -d                                       # base de datos y dependencias locales
./mvnw -q -DskipTests package                              # descargar dependencias, compilar y empaquetar
./mvnw spring-boot:run -Dspring-boot.run.profiles=local    # arrancar en http://localhost:8080
./mvnw test                                                # tests unitarios y de slice
./mvnw test -Dtest=<clase-de-test>                         # una clase
./mvnw test -Dtest='<clase-de-test>#<metodo-de-test>'      # un método
./mvnw verify                                              # todo: tests, integración (*IT) y comprobaciones
./mvnw spotless:apply                                      # formatear
./mvnw spotless:check checkstyle:check                     # formato y lint, sin modificar
```

Mientras trabajas, ejecuta solo la clase de test afectada.

## Mapa del repositorio

```text
src/main/java/<paquete-base>/
  <modulo>/              un paquete por área de negocio (pedidos, clientes)
    api/                 controladores REST y DTO de entrada y salida
    application/         casos de uso; aquí se abren las transacciones
    domain/              entidades y reglas de negocio; sin anotaciones web
    infrastructure/      repositorios JPA, clientes HTTP, mensajería
  config/                clases @Configuration y @ConfigurationProperties
src/main/resources/
  application.yml        configuración común; por perfil en application-<perfil>.yml
  db/migration/          migraciones Flyway: V<numero>__<descripcion>.sql
src/test/java/           mismos paquetes que main; *Test unitario, *IT de integración
pom.xml
```

`api` depende de `application`, y `application` de `domain`. `domain` no importa nada de las otras tres ni de Spring Web.

## Convenciones

- Inyección por constructor con campos `final`. Nada de `@Autowired` en campos ni en setters.
- Un controlador solo traduce HTTP: valida con `@Valid`, llama a un caso de uso y devuelve un DTO. Las entidades JPA no salen por la API.
- Los DTO son `record`. La validación va en el DTO con anotaciones de Bean Validation, no en condicionales dentro del controlador.
- `@Transactional` va en los métodos públicos de `application/`, nunca en controladores ni en repositorios. Las lecturas llevan `readOnly = true`.
- Una llamada a un método `@Transactional` desde la misma clase no pasa por el proxy y no abre transacción. Si la necesitas, mueve el método a otro bean.
- Los errores se lanzan como excepciones de dominio y se traducen en un único `@RestControllerAdvice` que devuelve `ProblemDetail`. Un controlador no captura excepciones para montar la respuesta a mano.
- Configuración con clases `@ConfigurationProperties` validadas. No disperses `@Value` por los servicios.
- Toda relación `@ManyToOne` y `@OneToOne` declara `fetch = FetchType.LAZY`. Lo que una consulta necesita se trae con `join fetch` o `@EntityGraph`; `spring.jpa.open-in-view` está en `false`.
- Las entidades no usan `@Data` de Lombok ni son `record`. Su `equals` y su `hashCode` se basan en <clave-de-identidad-de-las-entidades>.
- El esquema solo cambia con una migración nueva en `src/main/resources/db/migration/`. `spring.jpa.hibernate.ddl-auto` se queda en `validate`.
- Imports `jakarta.*` para persistencia, validación y servlet (Spring Boot 3 o posterior). No escribas `javax.persistence` ni `javax.validation`.
- Las dependencias que gestiona el BOM de Spring Boot van sin número de versión en `pom.xml`.
- Logs con SLF4J y parámetros: `log.info("Pedido {} creado", id)`. Sin `System.out`, sin concatenar cadenas y sin datos personales.

## Pruebas

- Test unitario (`*Test`): JUnit 5, Mockito y AssertJ, sin contexto de Spring. Es la opción por defecto para `domain` y `application`.
- Controladores con `@WebMvcTest` y `MockMvc`. Repositorios con `@DataJpaTest` contra la base de datos real en Testcontainers, no contra H2.
- `@SpringBootTest` solo en los `*IT` que prueban un flujo completo. Cada configuración de contexto distinta alarga la suite: reutiliza la de <clase-base-de-tests-de-integracion>.
- Para sustituir un bean en un test usa la anotación que ya usa el proyecto (`@MockitoBean` en las versiones recientes de Spring Boot, `@MockBean` en las anteriores). No mezcles las dos.
- El nombre del test describe el comportamiento: `rejectsOrderWithoutLines`, no `testCreate2`.
- Un bug corregido lleva el test que lo reproduce.

## Git

- Rama desde `main`: `<prefijo-de-rama>/<descripcion-corta>`.
- Commits pequeños en formato Conventional Commits, en inglés: `fix(orders): reject orders without lines`.
- No hagas `git push` ni abras una pull request sin que te lo pidan.

## Límites

No toques:

- Las migraciones ya aplicadas. Un cambio de esquema es un fichero `V<numero>__<descripcion>.sql` nuevo.
- `mvnw`, `.mvn/` y <ruta-del-pipeline-de-ci>.
- `application-prod.yml` y cualquier fichero con credenciales.

Pregunta antes de:

- Añadir o actualizar una dependencia o un plugin en `pom.xml`.
- Cambiar el contrato de un endpoint publicado: ruta, campos o códigos de estado.
- Crear una migración que borre o renombre columnas o tablas.
- Tocar la configuración de seguridad: `SecurityFilterChain`, CORS o roles.

## Terminado significa

- `./mvnw verify` termina sin errores.
- El cambio tiene tests y, si cambia la API, su documentación está actualizada en <ubicacion-de-la-documentacion-de-la-api>.
- No quedan `System.out`, código comentado ni `TODO` sin contexto.
- Has resumido qué has cambiado, cómo lo has probado y qué queda pendiente.
