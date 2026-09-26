#!/usr/bin/env bash
# Pruebas de instalar-plantilla.sh. Trabajan en un directorio temporal y sin red:
#
#   bash herramientas/tests/test_instalar.sh
#
# Sale con 0 si pasan todas y con 1 si falla alguna.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT="$AQUI/../instalar-plantilla.sh"
PLANTILLAS="$AQUI/../../plantillas"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/instalar-plantilla.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

PASAN=0
FALLAN=0
SALIDA=""
CODIGO=0
DESTINO=""

ok() { PASAN=$((PASAN + 1)); printf 'ok     %s\n' "$1"; }
fallo() { FALLAN=$((FALLAN + 1)); printf 'FALLO  %s\n' "$1"; }

# comprobar "descripción" comando...: pasa si el comando termina con 0.
comprobar() {
  local descripcion=$1
  shift
  if "$@" >/dev/null 2>&1; then ok "$descripcion"; else fallo "$descripcion"; fi
}

# Ejecuta el instalador y guarda la salida y el código sin que set -e corte la prueba.
lanzar() {
  CODIGO=0
  SALIDA="$(bash "$SCRIPT" "$@" 2>&1)" || CODIGO=$?
}

nuevo_destino() {
  DESTINO="$TMP/$1"
  mkdir -p "$DESTINO"
}

codigo_es() { [ "$CODIGO" -eq "$1" ]; }
codigo_no_es_cero() { [ "$CODIGO" -ne 0 ]; }
salida_contiene() { printf '%s\n' "$SALIDA" | grep -qF -- "$1"; }
salida_no_contiene() { ! salida_contiene "$1"; }
no_existe() { [ ! -e "$1" ]; }
contenido_es() { [ "$(cat "$1")" = "$2" ]; }
directorio_vacio() { [ -z "$(ls -A "$1")" ]; }

echo "== listar"
lanzar --listar
comprobar "--listar termina con 0" codigo_es 0
comprobar "--listar muestra doce stacks" [ "$(printf '%s\n' "$SALIDA" | grep -c .)" -eq 12 ]
comprobar "--listar incluye node-typescript-api" salida_contiene "node-typescript-api"
comprobar "--listar incluye legacy" salida_contiene "legacy"
for stack in $SALIDA; do
  comprobar "el stack listado $stack tiene plantilla" [ -f "$PLANTILLAS/stacks/$stack/AGENTS.md" ]
done

echo "== instalar"
nuevo_destino "instalar"
lanzar node-typescript-api "$DESTINO"
comprobar "instalar termina con 0" codigo_es 0
comprobar "AGENTS.md es copia exacta de la plantilla" cmp -s "$DESTINO/AGENTS.md" "$PLANTILLAS/stacks/node-typescript-api/AGENTS.md"
comprobar "CLAUDE.md se crea" [ -f "$DESTINO/CLAUDE.md" ]
comprobar "CLAUDE.md importa AGENTS.md" grep -qx '@AGENTS.md' "$DESTINO/CLAUDE.md"
comprobar "dice qué ha creado" salida_contiene "crear $DESTINO/AGENTS.md"
comprobar "dice cuál es el siguiente paso" salida_contiene "Siguiente paso"
comprobar "no crea ningún otro fichero" [ "$(ls -A "$DESTINO" | grep -c .)" -eq 2 ]

echo "== directorio actual por defecto y rutas con espacios"
nuevo_destino "con espacios en el nombre"
SALIDA="$(cd "$DESTINO" && bash "$SCRIPT" go-servicio 2>&1)" && CODIGO=0 || CODIGO=$?
comprobar "sin destino instala en el directorio actual" codigo_es 0
comprobar "AGENTS.md del stack de Go en una ruta con espacios" cmp -s "$DESTINO/AGENTS.md" "$PLANTILLAS/stacks/go-servicio/AGENTS.md"
comprobar "CLAUDE.md en una ruta con espacios" [ -f "$DESTINO/CLAUDE.md" ]

echo "== no sobrescribir"
nuevo_destino "no-sobrescribir"
printf 'contenido propio\n' > "$DESTINO/AGENTS.md"
lanzar astro "$DESTINO"
comprobar "con AGENTS.md existente termina con error" codigo_es 1
comprobar "no cambia el AGENTS.md existente" contenido_es "$DESTINO/AGENTS.md" "contenido propio"
comprobar "no crea CLAUDE.md" no_existe "$DESTINO/CLAUDE.md"
comprobar "no crea copia de seguridad" no_existe "$DESTINO/AGENTS.md.bak"
comprobar "explica que existe y nombra --forzar" salida_contiene "--forzar"

echo "== --forzar"
lanzar --forzar astro "$DESTINO"
comprobar "--forzar termina con 0" codigo_es 0
comprobar "--forzar sustituye AGENTS.md" cmp -s "$DESTINO/AGENTS.md" "$PLANTILLAS/stacks/astro/AGENTS.md"
comprobar "--forzar guarda el anterior en AGENTS.md.bak" contenido_es "$DESTINO/AGENTS.md.bak" "contenido propio"
comprobar "--forzar avisa de la copia de seguridad" salida_contiene "copia de seguridad"
lanzar astro --forzar "$DESTINO"
comprobar "--forzar funciona también después del stack" codigo_es 0

echo "== --dry-run"
nuevo_destino "dry-run"
lanzar --dry-run nextjs "$DESTINO"
comprobar "--dry-run termina con 0" codigo_es 0
comprobar "--dry-run no crea nada" directorio_vacio "$DESTINO"
comprobar "--dry-run dice lo que haría" salida_contiene "[dry-run]"
comprobar "--dry-run dice que no ha modificado nada" salida_contiene "No se ha modificado nada"
printf 'contenido propio\n' > "$DESTINO/AGENTS.md"
lanzar --dry-run nextjs "$DESTINO"
comprobar "--dry-run sin --forzar también se niega a sobrescribir" codigo_es 1
lanzar --dry-run --forzar nextjs "$DESTINO"
comprobar "--dry-run con --forzar termina con 0" codigo_es 0
comprobar "--dry-run con --forzar no cambia AGENTS.md" contenido_es "$DESTINO/AGENTS.md" "contenido propio"
comprobar "--dry-run con --forzar no crea la copia de seguridad" no_existe "$DESTINO/AGENTS.md.bak"

echo "== CLAUDE.md existente"
nuevo_destino "claude-sin-importacion"
printf '# Reglas antiguas\n' > "$DESTINO/CLAUDE.md"
lanzar libreria "$DESTINO"
comprobar "con CLAUDE.md existente termina con 0" codigo_es 0
comprobar "no cambia el CLAUDE.md existente" contenido_es "$DESTINO/CLAUDE.md" "# Reglas antiguas"
comprobar "avisa de que CLAUDE.md no importa AGENTS.md" salida_contiene "AVISO"
nuevo_destino "claude-con-importacion"
printf '@AGENTS.md\n\n## Claude Code\n' > "$DESTINO/CLAUDE.md"
lanzar libreria "$DESTINO"
comprobar "con CLAUDE.md que ya importa no avisa" salida_no_contiene "AVISO"
comprobar "y no lo cambia" grep -q '## Claude Code' "$DESTINO/CLAUDE.md"

echo "== errores de uso"
nuevo_destino "errores"
lanzar stack-que-no-existe "$DESTINO"
comprobar "stack inexistente termina con error" codigo_no_es_cero
comprobar "stack inexistente no crea nada" directorio_vacio "$DESTINO"
comprobar "stack inexistente lista los disponibles" salida_contiene "spring-boot-java"
lanzar ../base "$DESTINO"
comprobar "un nombre de stack con barras se rechaza" codigo_es 2
comprobar "y no crea nada" directorio_vacio "$DESTINO"
lanzar monorepo "$TMP/no-existe"
comprobar "destino inexistente termina con error" codigo_es 1
comprobar "destino inexistente no se crea" no_existe "$TMP/no-existe"
lanzar
comprobar "sin argumentos termina con 2" codigo_es 2
lanzar --opcion-inventada
comprobar "opción desconocida termina con 2" codigo_es 2
lanzar monorepo "$DESTINO" sobra
comprobar "un argumento de más termina con 2" codigo_es 2
lanzar --help
comprobar "--help termina con 0 y muestra el uso" salida_contiene "Uso:"

printf '\nResultado: %d comprobaciones correctas, %d fallidas\n' "$PASAN" "$FALLAN"
[ "$FALLAN" -eq 0 ]
