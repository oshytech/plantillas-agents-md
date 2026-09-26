#!/usr/bin/env bash
# Instala una plantilla de AGENTS.md en un proyecto.
#
# Uso:
#   instalar-plantilla.sh --listar
#   instalar-plantilla.sh [--dry-run] [--forzar] <stack> [directorio-destino]
#
# Copia el AGENTS.md del stack al directorio destino (por defecto, el actual) y crea un
# CLAUDE.md que lo importa, si no existe. No sobrescribe un AGENTS.md que ya esté:
# con --forzar lo sustituye y guarda antes una copia en AGENTS.md.bak.
# Con --dry-run dice lo que haría y no toca nada.
#
# Códigos de salida: 0 correcto, 1 no se ha instalado, 2 uso incorrecto.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STACKS="$AQUI/../plantillas/stacks"
BASE_CLAUDE="$AQUI/../plantillas/base/CLAUDE.md"

uso() { sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
error() { printf 'instalar-plantilla.sh: %s\n' "$1" >&2; }

listar() {
  local dir
  for dir in "$STACKS"/*/; do
    if [ -f "${dir}AGENTS.md" ]; then basename "$dir"; fi
  done
}

DRY_RUN=0
FORZAR=0
LISTAR=0
STACK=""
DESTINO=""

while [ $# -gt 0 ]; do
  case "$1" in
    --listar) LISTAR=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --forzar) FORZAR=1 ;;
    -h|--help) uso; exit 0 ;;
    -*) error "opción desconocida: $1"; uso >&2; exit 2 ;;
    *)
      if [ -z "$STACK" ]; then STACK="$1"
      elif [ -z "$DESTINO" ]; then DESTINO="$1"
      else error "sobra un argumento: $1"; uso >&2; exit 2
      fi ;;
  esac
  shift
done

if [ ! -d "$STACKS" ]; then
  error "no encuentro las plantillas en $STACKS. Ejecuta el script desde la carpeta del producto, sin moverlo."
  exit 1
fi

if [ "$LISTAR" -eq 1 ]; then
  listar
  exit 0
fi

if [ -z "$STACK" ]; then
  error "falta el nombre del stack. Los disponibles se ven con --listar."
  uso >&2
  exit 2
fi

case "$STACK" in
  */*|.*) error "nombre de stack no válido: $STACK"; exit 2 ;;
esac

ORIGEN="$STACKS/$STACK/AGENTS.md"
if [ ! -f "$ORIGEN" ]; then
  error "no existe el stack '$STACK'. Disponibles:"
  listar | sed 's/^/  /' >&2
  exit 1
fi

DESTINO="${DESTINO:-.}"
if [ ! -d "$DESTINO" ]; then
  error "el directorio destino no existe: $DESTINO"
  exit 1
fi

AGENTS="$DESTINO/AGENTS.md"
CLAUDE="$DESTINO/CLAUDE.md"

if [ -d "$AGENTS" ]; then
  error "$AGENTS es un directorio. No se ha tocado nada."
  exit 1
fi
if [ -e "$AGENTS" ] && [ "$FORZAR" -eq 0 ]; then
  error "ya existe $AGENTS. No se ha tocado nada."
  error "Para sustituirlo usa --forzar: se guarda antes una copia en AGENTS.md.bak."
  exit 1
fi

if [ "$DRY_RUN" -eq 1 ]; then
  HARIA="[dry-run] Se haría: "
else
  HARIA=""
fi

# 1. AGENTS.md
if [ -e "$AGENTS" ]; then
  if [ "$DRY_RUN" -eq 0 ]; then cp -p "$AGENTS" "$AGENTS.bak"; fi
  printf '%scopia de seguridad del AGENTS.md anterior en %s\n' "$HARIA" "$AGENTS.bak"
  if [ "$DRY_RUN" -eq 0 ]; then cp "$ORIGEN" "$AGENTS"; fi
  printf '%ssustituir %s por la plantilla %s\n' "$HARIA" "$AGENTS" "$STACK"
else
  if [ "$DRY_RUN" -eq 0 ]; then cp "$ORIGEN" "$AGENTS"; fi
  printf '%screar %s con la plantilla %s\n' "$HARIA" "$AGENTS" "$STACK"
fi

# 2. CLAUDE.md: solo se crea si no existe.
if [ -L "$CLAUDE" ]; then
  printf '%s es un enlace simbólico: no se toca.\n' "$CLAUDE"
elif [ -e "$CLAUDE" ]; then
  if grep -qE '(^|[[:space:]])@(\./)?AGENTS\.md' "$CLAUDE"; then
    printf '%s ya existe e importa AGENTS.md: no se toca.\n' "$CLAUDE"
  else
    printf 'AVISO: %s ya existe y no importa AGENTS.md. No se toca.\n' "$CLAUDE"
    printf '       Mientras no lo importe, Claude Code leerá solo CLAUDE.md y no verá la plantilla.\n'
    printf '       Añade una primera línea con el texto @AGENTS.md y mueve su contenido a AGENTS.md.\n'
  fi
else
  if [ "$DRY_RUN" -eq 0 ]; then
    if [ -f "$BASE_CLAUDE" ]; then cp "$BASE_CLAUDE" "$CLAUDE"; else printf '@AGENTS.md\n' > "$CLAUDE"; fi
  fi
  printf '%screar %s, que importa AGENTS.md\n' "$HARIA" "$CLAUDE"
fi

if [ "$DRY_RUN" -eq 1 ]; then
  printf '\nNo se ha modificado nada. Repite el comando sin la opción de simulación para instalar.\n'
  exit 0
fi

cat <<FIN

Siguiente paso:
  1. Abre $AGENTS y sustituye cada marcador <descripcion-en-minusculas> por el dato real.
  2. Ejecuta una vez cada comando del fichero y corrige los que no existan en tu proyecto.
  3. Borra el comentario inicial de los dos ficheros y pasa el auditor:
       python3 "$AQUI/auditar-instrucciones.py" --raiz "$DESTINO" "$AGENTS" "$CLAUDE"
FIN
