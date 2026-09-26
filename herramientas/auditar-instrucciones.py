#!/usr/bin/env python3
"""Audita ficheros de instrucciones para agentes de código (AGENTS.md, CLAUDE.md).

Uso:
    auditar-instrucciones.py [--json] [--minimo N] [--plantilla] [--raiz DIR] FICHERO...

Devuelve una puntuación de 0 a 100 por fichero y la lista de hallazgos, cada uno con
su regla, gravedad, línea, mensaje y arreglo.

Códigos de salida:
    0  todos los ficheros alcanzan la puntuación mínima (70 por defecto)
    1  algún fichero queda por debajo
    2  uso incorrecto: opción desconocida, fichero que no existe o no se puede leer

Puntuación: cada fichero empieza en 100. Cada hallazgo resta los puntos de su regla y
cada regla tiene un tope, de modo que un solo defecto repetido no hunde la nota.
La tabla completa se imprime con --reglas.

Solo usa la biblioteca estándar. Funciona con Python 3.9 o posterior.
OshyTech, https://oshy.tech
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

VERSION = "1.0.0"

# Límites documentados por las herramientas.
LIMITE_LINEAS = 200                 # objetivo de Claude Code para un CLAUDE.md
LIMITE_BYTES = 32768                # project_doc_max_bytes por defecto en Codex
LIMITE_OMISION = 4 * 1024 * 1024    # Claude Code omite un CLAUDE.md mayor

# Criterios propios del auditor (no son límites de ninguna herramienta).
LINEAS_DOBLE = 2 * LIMITE_LINEAS    # a partir de aquí la penalización por líneas se duplica
MAX_ANALISIS = 256 * 1024           # bytes que se analizan; el resto solo cuenta para el tamaño
MAX_LINEA = 2000                    # caracteres por línea que se analizan
MAX_HALLAZGOS_POR_REGLA = 20        # hallazgos que se listan por regla
ENFASIS_ADMITIDOS = 2               # marcas de énfasis que no penalizan
LARGO_MINIMO_DUPLICADA = 25         # una línea más corta no cuenta como duplicada
MINIMO_POR_DEFECTO = 70

ALTA, MEDIA, BAJA, INFO = "alta", "media", "baja", "info"

SECCIONES_CLAVE: List[Tuple[str, str]] = [
    ("comandos", r"comando|command|build|script|ejecu|arranc|instal|setup|usage"),
    ("estructura", r"estructura|arquitectura|mapa|director|carpeta|organiza|layout|structure|architecture|donde va"),
    ("convenciones", r"convenci|estilo|style|convention|guideline|reglas|como se escribe"),
    ("pruebas", r"prueba|test|verific|comprob"),
    ("límites", r"limite|no toques|no tocar|prohib|boundar|restric|permis|segur|security|pregunta antes"),
]

LENGUAJES_DE_SHELL = {"bash", "sh", "shell", "zsh", "console", "shellsession", "fish", "powershell", "ps1", "pwsh", "bat", "cmd"}

LANZADORES = {
    "npm", "pnpm", "yarn", "npx", "bun", "bunx", "node", "deno", "tsx", "tsc", "vitest", "jest", "eslint",
    "prettier", "turbo", "nx", "vite", "next", "astro", "playwright", "python", "python3", "pip", "pip3",
    "pipx", "uv", "uvx", "poetry", "pytest", "ruff", "mypy", "black", "tox", "alembic", "uvicorn",
    "gunicorn", "flask", "django-admin", "go", "gofmt",
    "golangci-lint", "make", "cargo", "mvn", "gradle", "java", "docker", "docker-compose", "kubectl",
    "helm", "terraform", "git", "gh", "composer", "php", "bundle", "rake", "rails", "dotnet", "bash",
    "sh", "curl", "psql", "flyway", "codex", "claude",
}

FRASES_VAGAS = [
    # Castellano (sin tildes: el texto se normaliza antes de comparar).
    r"codigo limpio", r"codigo de calidad", r"codigo mantenible", r"codigo legible", r"codigo elegante",
    r"buenas practicas", r"mejores practicas", r"cuando sea necesario", r"si es necesario",
    r"cuando proceda", r"si procede", r"cuando corresponda", r"segun convenga", r"cuando sea apropiado",
    r"cuando tenga sentido", r"en la medida de lo posible", r"siempre que sea posible", r"si es posible",
    r"lo mejor posible", r"ten cuidado", r"con cuidado", r"se cuidadoso", r"de forma adecuada",
    r"de manera adecuada", r"adecuadamente", r"apropiadamente", r"como es debido", r"alta calidad",
    r"maxima calidad", r"sentido comun", r"sigue los estandares", r"estandares de la industria",
    r"eres un experto", r"eres una experta", r"eres un ingeniero", r"eres un desarrollador",
    r"eres un programador", r"actua como un", r"asegurate de que todo funcion", r"haz lo correcto",
    r"procura\b", r"intenta (?:no|que|usar|evitar|mantener)\b",
    # Inglés.
    r"clean code", r"best practices?", r"good practices?", r"high[- ]quality", r"maintainable code",
    r"readable code", r"when necessary", r"if necessary", r"as needed", r"if needed", r"when needed",
    r"when appropriate", r"as appropriate", r"where appropriate", r"if possible", r"whenever possible",
    r"when it makes sense", r"as much as possible", r"be careful", r"carefully", r"properly",
    r"appropriately", r"common sense", r"industry standards?", r"follow (?:the )?standards",
    r"you are an? (?:expert|senior|world[- ]class|experienced)", r"act as an?\b",
    r"make sure everything works", r"do the right thing", r"try to\b",
]

PALABRAS_DE_ENFASIS = [
    "IMPORTANT", "IMPORTANTE", "NEVER", "NUNCA", "ALWAYS", "SIEMPRE", "MUST", "DEBES", "OBLIGATORIO",
    "MANDATORY", "CRITICAL", "CRITICO", "CRÍTICO", "WARNING", "ATENCION", "ATENCIÓN", "PROHIBIDO",
    "FORBIDDEN", "JAMAS", "JAMÁS", "URGENT", "URGENTE", "REQUIRED", "ABSOLUTELY", "DO NOT", "OJO",
]

ETIQUETAS_HTML = {
    "a", "b", "i", "p", "u", "br", "hr", "em", "ul", "ol", "li", "dl", "dt", "dd", "div", "span", "img",
    "kbd", "sub", "sup", "pre", "code", "table", "thead", "tbody", "tr", "td", "th", "details", "summary",
    "strong", "small", "mark", "del", "ins", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "button",
    "input", "form", "label", "select", "option", "textarea", "head", "body", "html", "script", "style",
    "link", "meta", "title", "nav", "main", "header", "footer", "section", "article", "aside", "svg",
    "path", "video", "audio", "canvas", "iframe", "picture", "source", "slot", "template", "center",
}

EXTENSIONES_DE_FICHERO = {
    "md", "mdx", "json", "yml", "yaml", "toml", "ts", "tsx", "js", "jsx", "mjs", "cjs", "py", "go", "java",
    "kt", "kts", "sh", "sql", "xml", "gradle", "lock", "txt", "html", "css", "scss", "astro", "vue",
    "svelte", "rb", "rs", "php", "cs", "ini", "cfg", "conf", "properties", "proto", "ipynb", "tf", "mod",
    "sum", "csv",
}

DIRECTORIOS_IGNORADOS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".gradle", ".next"}

RE_VALLA = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
RE_TITULO = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")
RE_ACENTOS_GRAVES = re.compile(r"`+")
RE_VAGAS = re.compile(r"\b(?:" + "|".join(FRASES_VAGAS) + r")", re.IGNORECASE)
RE_ENFASIS = re.compile(
    r"(?<![A-Za-zÁÉÍÓÚÑ])(?:" + "|".join(re.escape(p) for p in PALABRAS_DE_ENFASIS) + r")(?![A-Za-zÁÉÍÓÚÑ])"
    r"|!{2,}"
    r"|(?<![A-Za-zÁÉÍÓÚÑ])[A-ZÁÉÍÓÚÑ]{2,}(?: [A-ZÁÉÍÓÚÑ]{2,}){2,}(?![A-Za-zÁÉÍÓÚÑ])"
)
RE_MARCADOR = re.compile(r"<([a-z][a-z0-9]{0,40}(?:-[a-z0-9]{1,40}){0,20})>")
RE_MARCADOR_MAYUSCULAS = re.compile(r"<[A-Z][A-Z0-9_ ]{2,40}>|\{\{[^{}\n]{1,60}\}\}")
RE_PENDIENTE = re.compile(r"\b(?:TODO|FIXME|TBD|XXX|RELLENAR|PENDIENTE DE RELLENAR)\b")
RE_NEGACION = re.compile(
    r"\b(?:no|nunca|ni|sin|jamas|never|not|don't|dont|without|evita|evitar|avoid|prohibido|"
    r"en lugar de|en vez de|instead of)\b"
)
RE_RUTA_LOCAL = re.compile(
    r"/(?:Users|home)/[A-Za-z0-9._-]{1,64}"      # directorio personal en macOS y Linux
    r"|\b[A-Za-z]:\\[A-Za-z0-9._ -]{1,64}"        # ruta con letra de unidad en Windows
    r"|(?<![A-Za-z0-9._-])/root/[A-Za-z0-9._-]{1,64}"
)
RE_IMPORTACION = re.compile(r"(?:^|\s)@((?:[A-Za-z0-9_.~-]{1,64}/){0,12}[A-Za-z0-9_.-]{1,64}\.(?:md|mdx|txt))\b")
RE_IMPORTA_AGENTS = re.compile(r"(?:^|\s)@(?:[A-Za-z0-9_.~-]{1,64}/){0,12}AGENTS\.md\b")
RE_CLAVE_FRONTMATTER = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]{0,40})\s*:")

PATRONES_DE_SECRETO: List[Tuple[str, "re.Pattern[str]"]] = [
    ("clave privada", re.compile(r"-----BEGIN [A-Z ]{0,30}PRIVATE KEY-----")),
    ("clave de acceso de AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token de GitHub", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{30,255})\b")),
    ("token de Slack", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,255}")),
    ("clave de API", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,255}|[sr]k_(?:live|test)_[A-Za-z0-9]{8,255})")),
    ("clave de API de Google", re.compile(r"\bAIza[0-9A-Za-z_-]{30,64}")),
    ("token JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,2000}\.eyJ[A-Za-z0-9_-]{10,2000}\.[A-Za-z0-9_-]{5,2000}")),
]
RE_URL_CON_CREDENCIALES = re.compile(r"\b[a-z][a-z0-9+.-]{1,15}://[^/\s:@`]{1,64}:([^/\s:@`]{1,128})@")
RE_ASIGNACION_SECRETA = re.compile(
    r"(?<![A-Za-z0-9])([A-Za-z0-9_]{0,40}(?:password|passwd|contrasena|contraseña|secret|token|api_?key|access_?key)"
    r"[A-Za-z0-9_]{0,40})\s*(=|:)\s*[\"']?([^\s\"'`]{6,200})",
    re.IGNORECASE,
)
VALORES_DE_EJEMPLO = {"example", "ejemplo", "value", "valor", "string", "changeit", "secret", "password", "undefined", "null", "none", "false", "true"}


# --- Modelo -----------------------------------------------------------------------------


@dataclass
class Hallazgo:
    regla: str
    gravedad: str
    linea: int          # 0 cuando afecta a todo el fichero
    mensaje: str
    arreglo: str
    puntos: int


@dataclass
class Linea:
    numero: int
    texto: str          # original, recortado a MAX_LINEA caracteres
    en_codigo: bool     # dentro de un bloque con valla, vallas incluidas
    en_comentario: bool # dentro de un comentario HTML o del frontmatter
    visible: str        # texto sin comentarios HTML
    prosa: str          # texto visible sin los fragmentos de código en línea
    codigos: List[str]  # fragmentos de código en línea


@dataclass
class Bloque:
    lenguaje: str
    linea: int
    lineas: List[str] = field(default_factory=list)


@dataclass
class Documento:
    ruta: str
    nombre: str
    directorio: str
    bytes_totales: int
    lineas_totales: int
    truncado: bool
    utf8_valido: bool
    tiene_nulos: bool
    lineas: List[Linea]
    bloques: List[Bloque]
    claves_frontmatter: Set[str]
    tipo: str = "proyecto"

    def lineas_de_prosa(self) -> List[Linea]:
        return [l for l in self.lineas if not l.en_codigo and not l.en_comentario]


@dataclass
class Contexto:
    plantilla: bool
    raiz: Optional[str]
    nombres_en_raiz: Optional[Set[str]] = None


@dataclass
class Regla:
    id: str
    gravedad: str
    puntos: int
    tope: int
    descripcion: str
    funcion: Callable[..., List[Hallazgo]]


# --- Lectura y análisis del texto -------------------------------------------------------


def sin_tildes(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con los espacios colapsados: para comparar líneas."""
    return " ".join(sin_tildes(texto).lower().split())


def leer_bytes(ruta: str) -> Tuple[bytes, int, int]:
    """Devuelve (bytes a analizar, tamaño total, número total de líneas)."""
    total = os.path.getsize(ruta)
    saltos = 0
    ultimo = b""
    cabeza = b""
    with open(ruta, "rb") as fichero:
        while True:
            trozo = fichero.read(65536)
            if not trozo:
                break
            if len(cabeza) < MAX_ANALISIS:
                cabeza += trozo[: MAX_ANALISIS - len(cabeza)]
            saltos += trozo.count(b"\n")
            ultimo = trozo[-1:]
    lineas = saltos + (1 if total > 0 and ultimo != b"\n" else 0)
    return cabeza, total, lineas


def decodificar(datos: bytes, truncado: bool) -> Tuple[str, bool]:
    """Decodifica como UTF-8 sin fallar nunca. Devuelve (texto, era UTF-8 válido)."""
    if datos.startswith(b"\xef\xbb\xbf"):
        datos = datos[3:]
    try:
        return datos.decode("utf-8"), True
    except UnicodeDecodeError as error:
        cortado_en_el_borde = truncado and error.start >= len(datos) - 4
        return datos.decode("utf-8", errors="replace"), cortado_en_el_borde


def fragmentos_de_codigo(texto: str) -> List[Tuple[int, int, str]]:
    """Fragmentos de código en línea de una línea: (inicio, fin, contenido). Coste lineal."""
    tramos = [(m.start(), m.end()) for m in RE_ACENTOS_GRAVES.finditer(texto)]
    por_longitud: Dict[int, List[int]] = {}
    for indice, (inicio, fin) in enumerate(tramos):
        por_longitud.setdefault(fin - inicio, []).append(indice)
    punteros = {longitud: 0 for longitud in por_longitud}
    resultado: List[Tuple[int, int, str]] = []
    i = 0
    while i < len(tramos):
        inicio, fin = tramos[i]
        candidatos = por_longitud[fin - inicio]
        p = punteros[fin - inicio]
        while p < len(candidatos) and candidatos[p] <= i:
            p += 1
        punteros[fin - inicio] = p
        if p < len(candidatos):
            cierre = candidatos[p]
            resultado.append((inicio, tramos[cierre][1], texto[fin:tramos[cierre][0]].strip()))
            i = cierre + 1
        else:
            i += 1
    return resultado


def quitar_comentarios(texto: str, dentro: bool) -> Tuple[str, bool]:
    """Quita de una línea los comentarios HTML. Devuelve (texto visible, sigue dentro)."""
    visible: List[str] = []
    pos = 0
    while pos <= len(texto):
        if dentro:
            fin = texto.find("-->", pos)
            if fin < 0:
                return "".join(visible), True
            pos, dentro = fin + 3, False
        else:
            inicio = texto.find("<!--", pos)
            if inicio < 0:
                visible.append(texto[pos:])
                break
            visible.append(texto[pos:inicio])
            pos, dentro = inicio + 4, True
    return "".join(visible), dentro


def separar_prosa(visible: str) -> Tuple[str, List[str]]:
    """Separa el texto visible en prosa y fragmentos de código en línea."""
    partes: List[str] = []
    codigos: List[str] = []
    pos = 0
    for inicio, fin, contenido in fragmentos_de_codigo(visible):
        partes.append(visible[pos:inicio])
        partes.append(" ")
        codigos.append(contenido)
        pos = fin
    partes.append(visible[pos:])
    return "".join(partes), codigos


def limites_del_frontmatter(crudas: Sequence[str]) -> int:
    """Número de líneas que ocupa el frontmatter YAML inicial, o 0 si no lo hay."""
    if not crudas or crudas[0].strip() != "---":
        return 0
    for indice in range(1, min(len(crudas), 80)):
        if crudas[indice].strip() == "---":
            return indice + 1
    return 0


def analizar_lineas(crudas: Sequence[str]) -> Tuple[List[Linea], List[Bloque], Set[str]]:
    lineas: List[Linea] = []
    bloques: List[Bloque] = []
    claves: Set[str] = set()
    fin_frontmatter = limites_del_frontmatter(crudas)
    valla: Optional[Tuple[str, int]] = None
    en_comentario = False
    for indice, cruda in enumerate(crudas):
        numero = indice + 1
        texto = cruda[:MAX_LINEA]
        if indice < fin_frontmatter:
            clave = RE_CLAVE_FRONTMATTER.match(texto)
            if clave:
                claves.add(clave.group(1))
            lineas.append(Linea(numero, texto, False, True, "", "", []))
            continue
        marca = RE_VALLA.match(texto) if not en_comentario else None
        if valla is not None:
            cierra = marca and marca.group(1)[0] == valla[0] and len(marca.group(1)) >= valla[1] and not marca.group(2).strip()
            if cierra:
                valla = None
            else:
                bloques[-1].lineas.append(texto)
            lineas.append(Linea(numero, texto, True, False, "", "", []))
            continue
        if marca:
            valla = (marca.group(1)[0], len(marca.group(1)))
            palabras = marca.group(2).strip().split()
            bloques.append(Bloque(palabras[0].lower() if palabras else "", numero))
            lineas.append(Linea(numero, texto, True, False, "", "", []))
            continue
        empezaba_dentro = en_comentario
        visible, en_comentario = quitar_comentarios(texto, en_comentario)
        oculta = (empezaba_dentro or "<!--" in texto) and not visible.strip()
        prosa, codigos = separar_prosa(visible)
        lineas.append(Linea(numero, texto, False, oculta, visible, prosa, codigos))
    return lineas, bloques, claves


def cargar(ruta: str) -> Documento:
    datos, total, lineas_totales = leer_bytes(ruta)
    truncado = total > len(datos)
    texto, utf8_valido = decodificar(datos, truncado)
    tiene_nulos = "\x00" in texto
    texto = texto.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    lineas, bloques, claves = analizar_lineas(texto.split("\n"))
    absoluta = os.path.abspath(ruta)
    doc = Documento(
        ruta=ruta, nombre=os.path.basename(absoluta), directorio=os.path.dirname(absoluta),
        bytes_totales=total, lineas_totales=lineas_totales, truncado=truncado, utf8_valido=utf8_valido,
        tiene_nulos=tiene_nulos, lineas=lineas, bloques=bloques, claves_frontmatter=claves,
    )
    return doc


def importa_agents(doc: Documento) -> bool:
    return any(RE_IMPORTA_AGENTS.search(l.prosa) for l in doc.lineas_de_prosa())


def es_fichero_de_usuario(doc: Documento) -> bool:
    """True si es el CLAUDE.md o el AGENTS.md personal del directorio de usuario."""
    casa = os.path.expanduser("~")
    codex = os.environ.get("CODEX_HOME") or os.path.join(casa, ".codex")
    candidatos = {os.path.join(casa, ".claude", "CLAUDE.md"), os.path.join(codex, "AGENTS.md")}
    return os.path.join(doc.directorio, doc.nombre) in {os.path.abspath(c) for c in candidatos}


def detectar_tipo(doc: Documento, raiz: Optional[str]) -> str:
    """Clasifica el fichero. Las reglas de estructura solo se aplican al tipo «proyecto»."""
    nombre = doc.nombre.lower()
    en_rules = "/.claude/rules/" in doc.directorio.replace("\\", "/") + "/"
    if "paths" in doc.claves_frontmatter or en_rules:
        return "regla"
    if ".local." in nombre:
        return "local"
    if ".personal." in nombre or es_fichero_de_usuario(doc):
        return "personal"
    if importa_agents(doc):
        return "importador"
    if raiz is not None and os.path.abspath(raiz) != doc.directorio:
        return "anidado"
    return "proyecto"


# --- Reglas de un solo fichero ----------------------------------------------------------


def regla_vacio(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    if any(l.texto.strip() for l in doc.lineas):
        return []
    return [Hallazgo(regla.id, regla.gravedad, 0, "El fichero está vacío o solo contiene espacios.",
                     "Escribe las instrucciones o borra el fichero: un fichero vacío no aporta nada al agente.", regla.puntos)]


def regla_codificacion(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    if doc.utf8_valido and not doc.tiene_nulos:
        return []
    motivo = "contiene bytes nulos y no parece un fichero de texto" if doc.tiene_nulos else "no es UTF-8 válido"
    return [Hallazgo(regla.id, regla.gravedad, 0, "El fichero %s." % motivo,
                     "Guárdalo como texto en UTF-8. Los caracteres mal codificados llegan rotos al modelo.", regla.puntos)]


def regla_tamano(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    hallazgos: List[Hallazgo] = []
    if doc.bytes_totales > LIMITE_BYTES:
        extra = " Además supera los 4 MiB a partir de los cuales Claude Code omite un CLAUDE.md." if doc.bytes_totales > LIMITE_OMISION else ""
        hallazgos.append(Hallazgo(
            regla.id, ALTA, 0,
            "Ocupa %s bytes: supera los %s que Codex reserva por defecto para todos los ficheros de proyecto juntos (project_doc_max_bytes).%s"
            % (miles(doc.bytes_totales), miles(LIMITE_BYTES), extra),
            "Recorta el fichero. Codex lo corta sin avisar y deja fuera los ficheros anidados.", 40))
    if doc.lineas_totales > LIMITE_LINEAS:
        doble = doc.lineas_totales > LINEAS_DOBLE
        hallazgos.append(Hallazgo(
            regla.id, MEDIA, 0,
            "Tiene %d líneas: supera el objetivo de %d que la documentación de Claude Code da para un CLAUDE.md."
            % (doc.lineas_totales, LIMITE_LINEAS),
            "Borra lo que el agente puede deducir del código y mueve lo específico de una carpeta a un fichero anidado.",
            20 if doble else 10))
    return hallazgos


def lineas_utiles(bloque: Bloque) -> List[str]:
    return [l for l in bloque.lineas if l.strip() and not l.strip().startswith("#")]


def parece_comando(linea: str) -> bool:
    palabras = linea.strip().lstrip("$>").split()
    return bool(palabras) and (palabras[0] in LANZADORES or palabras[0].startswith("./"))


def tiene_bloque_de_comandos(doc: Documento) -> bool:
    for bloque in doc.bloques:
        utiles = lineas_utiles(bloque)
        if not utiles:
            continue
        if bloque.lenguaje in LENGUAJES_DE_SHELL:
            return True
        if bloque.lenguaje in ("", "text", "txt") and parece_comando(utiles[0]):
            return True
    return False


def regla_sin_comandos(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    if doc.tipo != "proyecto" or tiene_bloque_de_comandos(doc):
        return []
    return [Hallazgo(regla.id, regla.gravedad, 0, "No hay ningún bloque de código con comandos.",
                     "Añade una sección de comandos con un bloque ```bash: instalar, arrancar, tests, un solo test, lint y build.",
                     regla.puntos)]


def titulos(doc: Documento) -> List[str]:
    encontrados = []
    for linea in doc.lineas_de_prosa():
        coincidencia = RE_TITULO.match(linea.visible)
        if coincidencia:
            encontrados.append(normalizar(coincidencia.group(1)))
    return encontrados


def regla_secciones(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    if doc.tipo != "proyecto":
        return []
    cabeceras = titulos(doc)
    hallazgos = []
    for nombre, patron in SECCIONES_CLAVE:
        if not any(re.search(patron, cabecera) for cabecera in cabeceras):
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, 0, "Falta la sección de %s." % nombre,
                "Añade un título que la identifique (por ejemplo «## %s») con su contenido." % nombre.capitalize(),
                regla.puntos))
    return hallazgos


def regla_frases_vagas(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    hallazgos = []
    for linea in doc.lineas_de_prosa():
        plano = sin_tildes(linea.prosa)
        for coincidencia in RE_VAGAS.finditer(plano):
            # Si quitar las tildes no ha movido las posiciones, se cita el texto original.
            origen = linea.prosa if len(plano) == len(linea.prosa) else plano
            frase = origen[coincidencia.start():coincidencia.end()].lower()
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero, "Frase vaga: «%s»." % frase,
                "Sustitúyela por la regla concreta, con el fichero, el comando o el ejemplo que permite comprobarla, o bórrala.",
                regla.puntos))
    return hallazgos


def texto_de_los_bloques(doc: Documento) -> str:
    return " ".join(" ".join(linea.split()) for bloque in doc.bloques for linea in bloque.lineas)


def es_comando_en_linea(codigo: str) -> bool:
    palabras = codigo.split()
    return len(palabras) >= 2 and (palabras[0] in LANZADORES or palabras[0].startswith("./"))


def regla_comando_en_linea(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    en_bloques = texto_de_los_bloques(doc)
    vistos: Set[str] = set()
    hallazgos = []
    for linea in doc.lineas_de_prosa():
        if not linea.codigos:
            continue
        negada = sin_tildes(linea.visible).lower()
        for codigo in linea.codigos:
            comando = " ".join(codigo.split())
            if not es_comando_en_linea(comando) or comando in vistos or comando in en_bloques:
                continue
            antes = negada.split(sin_tildes(codigo).lower())[0]
            if RE_NEGACION.search(antes):
                continue
            vistos.add(comando)
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero,
                "El comando `%s` se cita en el texto y no aparece en ningún bloque de código." % recortar(comando, 80),
                "Añádelo al bloque de comandos, o cita el que ya está en el bloque.", regla.puntos))
    return hallazgos


def marcadores_de(linea: Linea) -> List[str]:
    encontrados = []
    texto = linea.texto if linea.en_codigo else linea.visible
    for coincidencia in RE_MARCADOR.finditer(texto):
        if coincidencia.group(1) not in ETIQUETAS_HTML:
            encontrados.append(coincidencia.group(0))
    encontrados.extend(m.group(0) for m in RE_MARCADOR_MAYUSCULAS.finditer(texto))
    if not linea.en_codigo:
        encontrados.extend(m.group(0) for m in RE_PENDIENTE.finditer(linea.prosa))
    return encontrados


def regla_marcadores(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    con_marcador = [(l, marcadores_de(l)) for l in doc.lineas if not l.en_comentario]
    con_marcador = [(l, m) for l, m in con_marcador if m]
    if not con_marcador:
        return []
    if ctx.plantilla:
        return [Hallazgo(regla.id, INFO, con_marcador[0][0].numero,
                         "%d líneas con marcadores por rellenar. No penalizan con --plantilla." % len(con_marcador),
                         "Sustitúyelos por los datos de tu proyecto antes de usar el fichero.", 0)]
    return [Hallazgo(regla.id, regla.gravedad, linea.numero,
                     "Marcador sin rellenar: %s." % recortar(", ".join(marcas), 100),
                     "Sustitúyelo por el dato real. En un comando, pon un ejemplo concreto del proyecto.", regla.puntos)
            for linea, marcas in con_marcador]


def enmascarar(valor: str) -> str:
    return valor[:4] + "…" if len(valor) > 4 else "…"


def valor_es_de_ejemplo(valor: str) -> bool:
    limpio = valor.strip("\"'`,;.)")
    if not limpio or limpio[0] in "<$%{*[(" or "://" in limpio or limpio.startswith(("/", "./")):
        return True
    if len(set(limpio.lower())) <= 2:
        return True
    return limpio.lower() in VALORES_DE_EJEMPLO or limpio.lower().startswith(("process.env", "os.environ", "env.", "tu_", "your_"))


def secretos_de(linea: Linea) -> List[Tuple[str, str]]:
    texto = linea.texto
    encontrados = [(nombre, m.group(0)) for nombre, patron in PATRONES_DE_SECRETO for m in patron.finditer(texto)]
    for m in RE_URL_CON_CREDENCIALES.finditer(texto):
        if not valor_es_de_ejemplo(m.group(1)):
            encontrados.append(("URL con credenciales", m.group(1)))
    if not encontrados:
        for m in RE_ASIGNACION_SECRETA.finditer(texto):
            dos_puntos_en_prosa = m.group(2) == ":" and not linea.en_codigo
            if not dos_puntos_en_prosa and not valor_es_de_ejemplo(m.group(3)):
                encontrados.append(("valor asignado a «%s»" % m.group(1), m.group(3)))
    return encontrados


def regla_secretos(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    hallazgos = []
    for linea in doc.lineas:
        for nombre, valor in secretos_de(linea):
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero, "Posible secreto (%s): %s" % (nombre, enmascarar(valor)),
                "Quítalo del fichero, revócalo si era real y deja solo el nombre de la variable de entorno.",
                regla.puntos))
    return hallazgos


def regla_rutas_locales(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    hallazgos = []
    for linea in doc.lineas:
        for coincidencia in RE_RUTA_LOCAL.finditer(linea.texto):
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero,
                "Ruta absoluta de una máquina concreta: %s" % recortar(coincidencia.group(0), 60),
                "Usa una ruta relativa a la raíz del repositorio. Lo que solo existe en tu máquina va en CLAUDE.local.md.",
                regla.puntos))
    return hallazgos


def regla_enfasis(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    marcas: List[Tuple[int, str]] = []
    for linea in doc.lineas_de_prosa():
        marcas.extend((linea.numero, m.group(0)) for m in RE_ENFASIS.finditer(linea.prosa))
    return [Hallazgo(regla.id, regla.gravedad, numero,
                     "Énfasis de más: «%s» (hay %d marcas en el fichero; se admiten %d)." % (recortar(texto, 40), len(marcas), ENFASIS_ADMITIDOS),
                     "Escribe la regla en texto normal y con su motivo. Reserva las mayúsculas para una o dos reglas.",
                     regla.puntos)
            for numero, texto in marcas[ENFASIS_ADMITIDOS:]]


def clave_de_linea(linea: Linea) -> str:
    """Forma normalizada de una línea de prosa, o cadena vacía si no es comparable."""
    texto = linea.visible.strip()
    if not texto or texto.startswith("#") or set(texto) <= set("|-: "):
        return ""
    texto = re.sub(r"^(?:[-*+]|\d{1,3}[.)])\s+(?:\[[ xX]\]\s+)?", "", texto)
    clave = normalizar(texto)
    return clave if len(clave) >= LARGO_MINIMO_DUPLICADA else ""


def regla_duplicadas(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    primeras: Dict[str, int] = {}
    hallazgos = []
    for linea in doc.lineas_de_prosa():
        clave = clave_de_linea(linea)
        if not clave:
            continue
        if clave in primeras:
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero, "Línea repetida: ya está en la línea %d." % primeras[clave],
                "Deja una sola. Dos copias de una regla acaban diciendo cosas distintas.", regla.puntos))
        else:
            primeras[clave] = linea.numero
    return hallazgos


def nombres_del_repositorio(raiz: str) -> Set[str]:
    """Nombres de fichero y de directorio que hay en el repositorio, hasta un tope."""
    nombres: Set[str] = set()
    base = raiz.rstrip(os.sep).count(os.sep)
    for actual, directorios, ficheros in os.walk(raiz):
        directorios[:] = [d for d in directorios if d not in DIRECTORIOS_IGNORADOS]
        if actual.count(os.sep) - base >= 8:
            directorios[:] = []
        nombres.update(ficheros)
        nombres.update(directorios)
        if len(nombres) > 50000:
            break
    return nombres


def es_candidata_a_ruta(codigo: str) -> bool:
    if not re.match(r"^[A-Za-z0-9_.][A-Za-z0-9_./+-]{1,200}$", codigo):
        return False
    if codigo.startswith(("..", "http", "www.")) or "..." in codigo or "//" in codigo:
        return False
    nombre = codigo.rstrip("/").rsplit("/", 1)[-1]
    if nombre == ".env" or (nombre.startswith(".env.") and nombre not in (".env.example", ".env.sample")):
        return False
    extension = nombre.rsplit(".", 1)[-1].lower() if "." in nombre.strip(".") else ""
    if "/" not in codigo:
        return extension in EXTENSIONES_DE_FICHERO
    return True


def ruta_existe(codigo: str, doc: Documento, ctx: Contexto) -> Optional[bool]:
    """True o False si se puede decidir; None si el texto no parece una ruta del repositorio."""
    assert ctx.raiz is not None and ctx.nombres_en_raiz is not None
    relativa = codigo.rstrip("/")
    if "/" not in codigo:
        return relativa in ctx.nombres_en_raiz
    for base in (ctx.raiz, doc.directorio):
        if os.path.exists(os.path.join(base, relativa)):
            return True
    primer = relativa.split("/", 1)[0]
    nombre = relativa.rsplit("/", 1)[-1]
    tiene_extension = "." in nombre.strip(".") and nombre.rsplit(".", 1)[-1].lower() in EXTENSIONES_DE_FICHERO
    primer_existe = os.path.exists(os.path.join(ctx.raiz, primer)) or os.path.exists(os.path.join(doc.directorio, primer))
    if tiene_extension or codigo.endswith("/") or primer_existe:
        return False
    return None


def regla_rutas_inexistentes(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    if ctx.raiz is None:
        return []
    vistas: Set[str] = set()
    hallazgos = []
    for linea in doc.lineas_de_prosa():
        for codigo in linea.codigos:
            if codigo in vistas or not es_candidata_a_ruta(codigo):
                continue
            vistas.add(codigo)
            if ruta_existe(codigo, doc, ctx) is False:
                hallazgos.append(Hallazgo(
                    regla.id, regla.gravedad, linea.numero, "La ruta `%s` no existe en el repositorio." % recortar(codigo, 80),
                    "Corrige la ruta o borra la línea: una instrucción que apunta a algo que no existe confunde al agente.",
                    regla.puntos))
    return hallazgos


def regla_importacion_en_agents(doc: Documento, ctx: Contexto, regla: Regla) -> List[Hallazgo]:
    nombre = doc.nombre.lower()
    if not (nombre.startswith("agents") and nombre.endswith(".md")):
        return []
    hallazgos = []
    for linea in doc.lineas_de_prosa():
        for coincidencia in RE_IMPORTACION.finditer(linea.prosa):
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero,
                "Importación `@%s` en un AGENTS.md: Codex no resuelve importaciones (comprobado en la versión 0.169.0)." % recortar(coincidencia.group(1), 60),
                "Menciona la ruta entre comillas invertidas para que el agente lea el documento cuando lo necesite.",
                regla.puntos))
    return hallazgos


# --- Reglas de pareja: AGENTS.md y CLAUDE.md del mismo directorio ----------------------


def regla_claude_sin_importacion(agents: Documento, claude: Documento, regla: Regla) -> List[Hallazgo]:
    if importa_agents(claude):
        return []
    return [Hallazgo(regla.id, regla.gravedad, 0,
                     "CLAUDE.md no importa el AGENTS.md que tiene al lado. Con la configuración por defecto, Claude Code leerá solo CLAUDE.md.",
                     "Pon `@AGENTS.md` como primera línea de CLAUDE.md y deja debajo solo lo específico de Claude Code.",
                     regla.puntos)]


def regla_duplicado_entre_ficheros(agents: Documento, claude: Documento, regla: Regla) -> List[Hallazgo]:
    en_agents = {clave_de_linea(l) for l in agents.lineas_de_prosa()}
    en_agents.discard("")
    hallazgos = []
    for linea in claude.lineas_de_prosa():
        if clave_de_linea(linea) in en_agents:
            hallazgos.append(Hallazgo(
                regla.id, regla.gravedad, linea.numero, "Esta línea está también en AGENTS.md.",
                "Déjala solo en AGENTS.md. CLAUDE.md lo importa y añade únicamente lo propio de Claude Code.",
                regla.puntos))
    return hallazgos


REGLAS: List[Regla] = [
    Regla("vacio", ALTA, 100, 100, "Fichero vacío o solo con espacios", regla_vacio),
    Regla("codificacion", MEDIA, 10, 10, "Fichero que no es UTF-8 válido o contiene bytes nulos", regla_codificacion),
    Regla("tamano", ALTA, 40, 40, "Más de 32.768 bytes (40 puntos), de 200 líneas (10) o de 400 líneas (20)", regla_tamano),
    Regla("sin-comandos", ALTA, 20, 20, "Ningún bloque de código con comandos", regla_sin_comandos),
    Regla("secciones", MEDIA, 5, 25, "Falta una sección clave: comandos, estructura, convenciones, pruebas o límites", regla_secciones),
    Regla("frases-vagas", MEDIA, 4, 20, "Frases vagas en castellano o en inglés", regla_frases_vagas),
    Regla("comando-en-linea", BAJA, 2, 10, "Comando citado en el texto que no está en ningún bloque", regla_comando_en_linea),
    Regla("marcadores", MEDIA, 3, 15, "Marcadores de plantilla sin rellenar (no penaliza con --plantilla)", regla_marcadores),
    Regla("secretos", ALTA, 30, 60, "Posibles secretos: claves, tokens, contraseñas", regla_secretos),
    Regla("rutas-locales", MEDIA, 8, 16, "Rutas absolutas de una máquina concreta", regla_rutas_locales),
    Regla("enfasis", BAJA, 2, 10, "Más de dos marcas de énfasis en mayúsculas o con exclamaciones", regla_enfasis),
    Regla("duplicadas", BAJA, 3, 12, "Líneas repetidas dentro del fichero", regla_duplicadas),
    Regla("rutas-inexistentes", MEDIA, 3, 15, "Rutas citadas que no existen en el repositorio (solo con --raiz)", regla_rutas_inexistentes),
    Regla("importacion-en-agents", MEDIA, 5, 10, "Importaciones con @ en un AGENTS.md, que Codex no resuelve", regla_importacion_en_agents),
]

REGLAS_DE_PAREJA: List[Regla] = [
    Regla("claude-sin-importacion", ALTA, 20, 20, "CLAUDE.md que no importa el AGENTS.md del mismo directorio", regla_claude_sin_importacion),
    Regla("duplicado-entre-ficheros", MEDIA, 3, 15, "Líneas de CLAUDE.md que ya están en AGENTS.md", regla_duplicado_entre_ficheros),
]

TOPES: Dict[str, int] = {r.id: r.tope for r in REGLAS + REGLAS_DE_PAREJA}
TIPOS_SIN_ESTRUCTURA = {
    "regla": "regla por rutas",
    "local": "notas locales",
    "personal": "preferencias personales",
    "importador": "importa AGENTS.md; las secciones y los comandos se comprueban allí",
    "anidado": "fichero anidado",
}


# --- Auditoría y puntuación --------------------------------------------------------------


def miles(numero: int) -> str:
    return "{:,}".format(numero).replace(",", ".")


def recortar(texto: str, largo: int) -> str:
    return texto if len(texto) <= largo else texto[: largo - 1] + "…"


def auditar_documento(doc: Documento, ctx: Contexto) -> List[Hallazgo]:
    vacio = REGLAS[0].funcion(doc, ctx, REGLAS[0])
    if vacio:
        return vacio
    hallazgos: List[Hallazgo] = []
    for regla in REGLAS[1:]:
        hallazgos.extend(regla.funcion(doc, ctx, regla))
    return hallazgos


def son_el_mismo_fichero(a: Documento, b: Documento) -> bool:
    ruta_a, ruta_b = os.path.join(a.directorio, a.nombre), os.path.join(b.directorio, b.nombre)
    return os.path.realpath(ruta_a) == os.path.realpath(ruta_b)


def auditar_parejas(docs: Sequence[Documento], hallazgos: Dict[int, List[Hallazgo]]) -> None:
    """Añade los hallazgos de pareja al CLAUDE.md de cada directorio que tenga los dos."""
    por_directorio: Dict[str, Dict[str, int]] = {}
    for indice, doc in enumerate(docs):
        if doc.nombre in ("AGENTS.md", "CLAUDE.md"):
            por_directorio.setdefault(doc.directorio, {})[doc.nombre] = indice
    for pareja in por_directorio.values():
        if len(pareja) < 2:
            continue
        agents, claude = docs[pareja["AGENTS.md"]], docs[pareja["CLAUDE.md"]]
        if son_el_mismo_fichero(agents, claude):
            continue
        for regla in REGLAS_DE_PAREJA:
            hallazgos[pareja["CLAUDE.md"]].extend(regla.funcion(agents, claude, regla))


def desglosar(hallazgos: Sequence[Hallazgo]) -> Dict[str, int]:
    """Puntos que resta cada regla, ya con su tope aplicado."""
    restas: Dict[str, int] = {}
    for hallazgo in hallazgos:
        restas[hallazgo.regla] = restas.get(hallazgo.regla, 0) + hallazgo.puntos
    return {regla: min(puntos, TOPES[regla]) for regla, puntos in restas.items() if puntos > 0}


def puntuar(hallazgos: Sequence[Hallazgo]) -> int:
    return max(0, 100 - sum(desglosar(hallazgos).values()))


def auditar(rutas: Sequence[str], plantilla: bool = False, raiz: Optional[str] = None) -> List[dict]:
    """Audita los ficheros y devuelve un resultado por fichero, en el orden recibido."""
    ctx = Contexto(plantilla=plantilla, raiz=os.path.abspath(raiz) if raiz else None)
    if ctx.raiz:
        ctx.nombres_en_raiz = nombres_del_repositorio(ctx.raiz)
    docs = [cargar(ruta) for ruta in rutas]
    for doc in docs:
        doc.tipo = detectar_tipo(doc, ctx.raiz)
    hallazgos = {indice: auditar_documento(doc, ctx) for indice, doc in enumerate(docs)}
    auditar_parejas(docs, hallazgos)
    resultados = []
    for indice, doc in enumerate(docs):
        ordenados = sorted(hallazgos[indice], key=lambda h: (h.linea, h.regla, h.mensaje))
        resultados.append({
            "fichero": doc.ruta, "tipo": doc.tipo, "lineas": doc.lineas_totales, "bytes": doc.bytes_totales,
            "analisis_parcial": doc.truncado, "puntuacion": puntuar(ordenados), "desglose": desglosar(ordenados),
            "hallazgos": [vars(h) for h in ordenados],
        })
    return resultados


# --- Salida -----------------------------------------------------------------------------


def limitar_por_regla(hallazgos: Sequence[dict]) -> Tuple[List[dict], Dict[str, int]]:
    """Recorta la lista a MAX_HALLAZGOS_POR_REGLA por regla. Devuelve (lista, omitidos)."""
    cuenta: Dict[str, int] = {}
    visibles, omitidos = [], {}
    for hallazgo in hallazgos:
        cuenta[hallazgo["regla"]] = cuenta.get(hallazgo["regla"], 0) + 1
        if cuenta[hallazgo["regla"]] <= MAX_HALLAZGOS_POR_REGLA:
            visibles.append(hallazgo)
        else:
            omitidos[hallazgo["regla"]] = omitidos.get(hallazgo["regla"], 0) + 1
    return visibles, omitidos


def texto_de_resultado(resultado: dict, minimo: int) -> str:
    aprobado = resultado["puntuacion"] >= minimo
    salida = ["%s: %d/100 (%s, mínimo %d)" % (resultado["fichero"], resultado["puntuacion"], "aprobado" if aprobado else "suspenso", minimo)]
    detalle = "  tipo %s, %d líneas, %s bytes" % (resultado["tipo"], resultado["lineas"], miles(resultado["bytes"]))
    if resultado["tipo"] in TIPOS_SIN_ESTRUCTURA:
        detalle += " (%s: no se le exigen secciones ni bloque de comandos)" % TIPOS_SIN_ESTRUCTURA[resultado["tipo"]]
    salida.append(detalle)
    if resultado["analisis_parcial"]:
        salida.append("  Fichero muy grande: solo se han analizado los primeros %s bytes." % miles(MAX_ANALISIS))
    visibles, omitidos = limitar_por_regla(resultado["hallazgos"])
    for h in visibles:
        donde = "línea %d" % h["linea"] if h["linea"] else "fichero"
        resta = "-%d" % h["puntos"] if h["puntos"] else "no resta"
        salida.append("  [%s] %s, %s (%s)" % (h["gravedad"], h["regla"], donde, resta))
        salida.append("      %s" % h["mensaje"])
        salida.append("      Arreglo: %s" % h["arreglo"])
    for regla, cuantos in sorted(omitidos.items()):
        salida.append("  ... y %d hallazgos más de la regla %s." % (cuantos, regla))
    if resultado["desglose"]:
        partes = ["%s -%d" % (regla, puntos) for regla, puntos in sorted(resultado["desglose"].items())]
        salida.append("  Resta por regla, con topes: " + ", ".join(partes))
    elif not resultado["hallazgos"]:
        salida.append("  Sin hallazgos.")
    return "\n".join(salida)


def imprimir_texto(resultados: Sequence[dict], minimo: int) -> None:
    for resultado in resultados:
        print(texto_de_resultado(resultado, minimo))
        print()
    suspensos = sum(1 for r in resultados if r["puntuacion"] < minimo)
    print("Resumen: %d ficheros auditados, %d por debajo del mínimo (%d)." % (len(resultados), suspensos, minimo))


def imprimir_json(resultados: Sequence[dict], minimo: int, plantilla: bool) -> None:
    for resultado in resultados:
        resultado["aprobado"] = resultado["puntuacion"] >= minimo
    informe = {
        "version": VERSION, "minimo": minimo, "plantilla": plantilla,
        "aprobado": all(r["aprobado"] for r in resultados), "ficheros": list(resultados),
    }
    print(json.dumps(informe, ensure_ascii=False, indent=2))


def imprimir_reglas() -> None:
    print("Regla                      Gravedad  Puntos  Tope  Qué detecta")
    for regla in REGLAS + REGLAS_DE_PAREJA:
        print("%-26s %-9s %6d %5d  %s" % (regla.id, regla.gravedad, regla.puntos, regla.tope, regla.descripcion))


# --- Línea de comandos -------------------------------------------------------------------


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="auditar-instrucciones.py",
        description="Puntúa de 0 a 100 un AGENTS.md o un CLAUDE.md y dice qué arreglar.",
        epilog="Sale con 0 si todos los ficheros alcanzan el mínimo, con 1 si alguno no llega y con 2 si el uso es incorrecto.",
    )
    parser.add_argument("ficheros", nargs="*", metavar="FICHERO", help="ficheros de instrucciones que se auditan")
    parser.add_argument("--json", action="store_true", help="salida en JSON")
    parser.add_argument("--minimo", type=int, default=MINIMO_POR_DEFECTO, metavar="N", help="puntuación mínima para aprobar, de 0 a 100 (por defecto, 70)")
    parser.add_argument("--plantilla", action="store_true", help="no penaliza los marcadores sin rellenar")
    parser.add_argument("--raiz", metavar="DIR", help="raíz del repositorio: comprueba que las rutas citadas existen")
    parser.add_argument("--reglas", action="store_true", help="muestra la tabla de reglas y puntos, y termina")
    parser.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    return parser


def validar_argumentos(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if not args.ficheros:
        parser.error("indica al menos un fichero")
    if not 0 <= args.minimo <= 100:
        parser.error("--minimo tiene que estar entre 0 y 100")
    if args.raiz is not None and not os.path.isdir(args.raiz):
        parser.error("--raiz no es un directorio: %s" % args.raiz)
    for ruta in args.ficheros:
        if not os.path.isfile(ruta):
            parser.error("no existe o no es un fichero: %s" % ruta)
        if not os.access(ruta, os.R_OK):
            parser.error("no se puede leer: %s" % ruta)


def main(argv: Optional[Sequence[str]] = None) -> int:
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    parser = crear_parser()
    args = parser.parse_args(argv)
    if args.reglas:
        imprimir_reglas()
        return 0
    validar_argumentos(parser, args)
    try:
        resultados = auditar(args.ficheros, plantilla=args.plantilla, raiz=args.raiz)
    except OSError as error:
        print("auditar-instrucciones.py: error: no se puede leer: %s" % error, file=sys.stderr)
        return 2
    if args.json:
        imprimir_json(resultados, args.minimo, args.plantilla)
    else:
        imprimir_texto(resultados, args.minimo)
    return 0 if all(r["puntuacion"] >= args.minimo for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
