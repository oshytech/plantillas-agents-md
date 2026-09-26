#!/usr/bin/env python3
"""Pruebas de auditar-instrucciones.py. Se ejecutan sin red y sin dependencias:

    python3 herramientas/tests/test_auditar.py

Cada regla tiene al menos un caso que la dispara y otro que no. Las cadenas que
parecen secretos o rutas personales se construyen en tiempo de ejecución para que
este fichero no contenga ninguna.
"""
import glob
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.dont_write_bytecode = True

AQUI = os.path.dirname(os.path.abspath(__file__))
HERRAMIENTAS = os.path.dirname(AQUI)
PRODUCTO = os.path.dirname(HERRAMIENTAS)
CASOS = os.path.join(AQUI, "casos")
SCRIPT = os.path.join(HERRAMIENTAS, "auditar-instrucciones.py")


def cargar_auditor():
    spec = importlib.util.spec_from_file_location("auditar_instrucciones", SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules["auditar_instrucciones"] = modulo
    spec.loader.exec_module(modulo)
    return modulo


auditor = cargar_auditor()


def leer_caso(nombre):
    with io.open(os.path.join(CASOS, nombre), encoding="utf-8") as fichero:
        return fichero.read()


BUENO = leer_caso("agents-bueno.md")
MALO = leer_caso("agents-malo.md")
VALLA = "`" * 3
COMANDOS = "## Comandos\n\n" + VALLA + "bash\nnpm test\n" + VALLA + "\n"
RUTA_UNIX = "/" + "Users" + "/dev/proyectos/tienda"
RUTA_LINUX = "/" + "home" + "/dev/app"
CLAVE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
TOKEN_GITHUB = "ghp_" + "a1B2" * 9
CLAVE_PRIVADA = "-----BEGIN " + "RSA PRIVATE KEY-----"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="auditar-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def escribir(self, nombre, contenido, binario=False):
        ruta = os.path.join(self.tmp, nombre)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        if binario:
            with open(ruta, "wb") as fichero:
                fichero.write(contenido)
        else:
            with io.open(ruta, "w", encoding="utf-8", newline="") as fichero:
                fichero.write(contenido)
        return ruta

    def auditar(self, contenido, nombre="AGENTS.md", binario=False, **opciones):
        ruta = self.escribir(nombre, contenido, binario)
        return auditor.auditar([ruta], **opciones)[0]

    def reglas(self, resultado, solo_con_puntos=True):
        return {h["regla"] for h in resultado["hallazgos"] if h["puntos"] > 0 or not solo_con_puntos}

    def assertDispara(self, regla, resultado):
        self.assertIn(regla, self.reglas(resultado), "se esperaba un hallazgo de %s" % regla)

    def assertNoDispara(self, regla, resultado):
        self.assertNotIn(regla, self.reglas(resultado), "no se esperaba ningún hallazgo de %s" % regla)


class FicheroBuenoYMalo(Base):
    def test_el_fichero_bueno_saca_cien_sin_hallazgos(self):
        resultado = self.auditar(BUENO)
        self.assertEqual(resultado["puntuacion"], 100)
        self.assertEqual(resultado["hallazgos"], [])
        self.assertEqual(resultado["tipo"], "proyecto")

    def test_el_fichero_malo_suspende_y_dispara_las_reglas_esperadas(self):
        resultado = self.auditar(MALO)
        self.assertLess(resultado["puntuacion"], 50)
        esperadas = {"sin-comandos", "secciones", "frases-vagas", "comando-en-linea", "marcadores",
                     "secretos", "rutas-locales", "enfasis", "duplicadas"}
        self.assertTrue(esperadas <= self.reglas(resultado), esperadas - self.reglas(resultado))

    def test_cada_hallazgo_trae_los_cinco_campos(self):
        for hallazgo in self.auditar(MALO)["hallazgos"]:
            self.assertTrue(hallazgo["regla"] and hallazgo["mensaje"] and hallazgo["arreglo"])
            self.assertIn(hallazgo["gravedad"], ("alta", "media", "baja", "info"))
            self.assertIsInstance(hallazgo["linea"], int)

    def test_el_resultado_es_determinista(self):
        self.assertEqual(self.auditar(MALO), self.auditar(MALO))


class ReglaVacio(Base):
    def test_dispara_con_fichero_vacio(self):
        resultado = self.auditar("")
        self.assertDispara("vacio", resultado)
        self.assertEqual(resultado["puntuacion"], 0)

    def test_dispara_con_solo_espacios(self):
        self.assertEqual(self.auditar(" \n\t\n\n")["puntuacion"], 0)

    def test_no_dispara_con_contenido(self):
        self.assertNoDispara("vacio", self.auditar(BUENO))


class ReglaCodificacion(Base):
    def test_dispara_con_latin1(self):
        resultado = self.auditar(BUENO.encode("latin-1"), binario=True)
        self.assertDispara("codificacion", resultado)

    def test_dispara_con_bytes_nulos(self):
        self.assertDispara("codificacion", self.auditar(b"# Titulo\x00\x00\n" + BUENO.encode("utf-8"), binario=True))

    def test_no_dispara_con_utf8_ni_con_bom(self):
        self.assertNoDispara("codificacion", self.auditar(BUENO))
        con_bom = self.auditar(b"\xef\xbb\xbf" + BUENO.encode("utf-8"), binario=True)
        self.assertEqual(con_bom["puntuacion"], 100)

    def test_los_saltos_de_linea_de_windows_no_cambian_la_nota(self):
        self.assertEqual(self.auditar(BUENO.replace("\n", "\r\n"))["puntuacion"], 100)


class ReglaTamano(Base):
    def relleno(self, lineas):
        return BUENO + "".join("- Regla propia número %d del proyecto de ejemplo.\n" % n for n in range(lineas))

    def test_dispara_por_lineas(self):
        resultado = self.auditar(self.relleno(170))
        self.assertGreater(resultado["lineas"], auditor.LIMITE_LINEAS)
        self.assertEqual(resultado["desglose"].get("tamano"), 10)

    def test_resta_el_doble_por_encima_de_cuatrocientas_lineas(self):
        self.assertEqual(self.auditar(self.relleno(380))["desglose"].get("tamano"), 20)

    def test_dispara_por_bytes(self):
        resultado = self.auditar(BUENO + "- " + "palabra " * 4500 + "\n")
        self.assertGreater(resultado["bytes"], auditor.LIMITE_BYTES)
        self.assertEqual(resultado["desglose"].get("tamano"), 40)

    def test_no_dispara_en_el_limite_exacto(self):
        lineas_base = BUENO.count("\n")
        resultado = self.auditar(self.relleno(auditor.LIMITE_LINEAS - lineas_base))
        self.assertEqual(resultado["lineas"], auditor.LIMITE_LINEAS)
        self.assertNoDispara("tamano", resultado)


class ReglaSinComandos(Base):
    def test_dispara_sin_bloque_de_codigo(self):
        self.assertDispara("sin-comandos", self.auditar("# P\n\n## Comandos\n\nUsa npm para todo.\n"))

    def test_dispara_si_el_unico_bloque_es_un_arbol(self):
        texto = "# P\n\n" + VALLA + "text\nsrc/\n  app.ts\n" + VALLA + "\n"
        self.assertDispara("sin-comandos", self.auditar(texto))

    def test_no_dispara_con_bloque_bash(self):
        self.assertNoDispara("sin-comandos", self.auditar(BUENO))

    def test_no_dispara_con_bloque_sin_lenguaje_que_empieza_por_un_comando(self):
        texto = "# P\n\n" + VALLA + "\n./gradlew test\n" + VALLA + "\n"
        self.assertNoDispara("sin-comandos", self.auditar(texto))


class ReglaSecciones(Base):
    def test_dispara_por_cada_seccion_que_falta(self):
        resultado = self.auditar(BUENO.replace("## Límites", "## Otras cosas").replace("## Pruebas", "## Varios"))
        mensajes = [h["mensaje"] for h in resultado["hallazgos"] if h["regla"] == "secciones"]
        self.assertEqual(len(mensajes), 2)
        self.assertEqual(resultado["desglose"]["secciones"], 10)

    def test_no_dispara_con_las_cinco(self):
        self.assertNoDispara("secciones", self.auditar(BUENO))

    def test_reconoce_titulos_en_ingles(self):
        texto = "# P\n\n## Commands\n\n" + VALLA + "sh\nmake test\n" + VALLA + "\n\n## Project structure\n\nx\n\n" \
                "## Code style\n\nx\n\n## Testing\n\nx\n\n## Boundaries\n\nx\n"
        self.assertNoDispara("secciones", self.auditar(texto))

    def test_un_titulo_dentro_de_un_bloque_de_codigo_no_cuenta(self):
        texto = BUENO.replace("## Límites", VALLA + "text\n## Límites\n" + VALLA)
        self.assertDispara("secciones", self.auditar(texto))


class ReglaFrasesVagas(Base):
    def test_dispara_en_castellano_y_en_ingles(self):
        resultado = self.auditar(BUENO + "- Escribe código limpio.\n- Follow best practices.\n")
        vagas = [h for h in resultado["hallazgos"] if h["regla"] == "frases-vagas"]
        self.assertEqual(len(vagas), 2)
        self.assertEqual(resultado["puntuacion"], 92)

    def test_dispara_con_el_rol(self):
        self.assertDispara("frases-vagas", self.auditar(BUENO + "Eres un experto en TypeScript.\n"))

    def test_no_dispara_dentro_de_codigo_ni_en_comentarios(self):
        texto = BUENO + "- El lema `clean code` es el nombre de un paquete.\n<!-- buenas prácticas -->\n" \
                + VALLA + "text\nbest practices\n" + VALLA + "\n"
        self.assertNoDispara("frases-vagas", self.auditar(texto))

    def test_tiene_tope(self):
        resultado = self.auditar(BUENO + "".join("- Caso %d: hazlo adecuadamente.\n" % n for n in range(9)))
        self.assertEqual(resultado["desglose"]["frases-vagas"], 20)


class ReglaComandoEnLinea(Base):
    def test_dispara_si_el_comando_no_esta_en_ningun_bloque(self):
        resultado = self.auditar(BUENO + "- Para la cobertura lanza `pnpm test --coverage`.\n")
        self.assertDispara("comando-en-linea", resultado)

    def test_no_dispara_si_esta_en_un_bloque(self):
        self.assertNoDispara("comando-en-linea", self.auditar(BUENO + "- Lanza `pnpm lint` al terminar.\n"))

    def test_no_dispara_con_una_prohibicion(self):
        resultado = self.auditar(BUENO + "- No ejecutes `git push --force` en ramas compartidas.\n")
        self.assertNoDispara("comando-en-linea", resultado)

    def test_no_dispara_con_el_nombre_de_una_herramienta(self):
        self.assertNoDispara("comando-en-linea", self.auditar(BUENO + "- El formato lo aplica `prettier`.\n"))


class ReglaMarcadores(Base):
    def test_dispara_con_marcador_de_plantilla(self):
        resultado = self.auditar(BUENO + "- Despliegue en <plataforma-de-despliegue>.\n")
        self.assertDispara("marcadores", resultado)
        self.assertEqual(resultado["puntuacion"], 97)

    def test_dispara_dentro_de_un_bloque_de_codigo(self):
        texto = BUENO.replace("pnpm lint  ", "pnpm vitest run <ruta-del-test>  ")
        self.assertDispara("marcadores", self.auditar(texto))

    def test_dispara_con_pendientes(self):
        self.assertDispara("marcadores", self.auditar(BUENO + "- TODO: escribir las reglas de despliegue.\n"))

    def test_con_plantilla_no_penaliza_pero_informa(self):
        resultado = self.auditar(BUENO + "- Despliegue en <plataforma-de-despliegue>.\n", plantilla=True)
        self.assertEqual(resultado["puntuacion"], 100)
        self.assertIn("marcadores", self.reglas(resultado, solo_con_puntos=False))

    def test_no_dispara_con_html_genericos_ni_comentarios(self):
        texto = BUENO + "- Usa `List<Order>` y el elemento <button> o <br>.\n<!-- cambia <nombre-del-proyecto> -->\n" \
                "- No quedan `TODO` sin contexto.\n"
        self.assertNoDispara("marcadores", self.auditar(texto))


class ReglaSecretos(Base):
    def test_dispara_con_formatos_conocidos(self):
        for secreto in (CLAVE_AWS, TOKEN_GITHUB, CLAVE_PRIVADA):
            resultado = self.auditar(BUENO + "- Credencial de pruebas: " + secreto + "\n")
            self.assertDispara("secretos", resultado)
            self.assertLessEqual(resultado["puntuacion"], 70)

    def test_dispara_con_asignacion_y_con_url_con_credenciales(self):
        self.assertDispara("secretos", self.auditar(BUENO + "DB_PASSWORD=tienda2024\n"))
        url = "postgres://tienda:" + "s3cr3t0" + "@localhost:5432/tienda"
        self.assertDispara("secretos", self.auditar(BUENO + "- La base de datos es " + url + "\n"))

    def test_no_muestra_el_valor_completo(self):
        resultado = self.auditar(BUENO + "- Clave: " + CLAVE_AWS + "\n")
        self.assertNotIn(CLAVE_AWS, json.dumps(resultado))

    def test_no_dispara_con_nombres_de_variable_ni_marcadores(self):
        texto = BUENO + "- El token se lee de la variable `PAYMENTS_TOKEN`.\n" + VALLA + "bash\n" \
                "export API_KEY=<tu-clave>\nexport TOKEN=$TOKEN_DE_PRUEBAS\nAUTH_TOKEN_URL=https://example.com/token\n" + VALLA + "\n"
        self.assertNoDispara("secretos", self.auditar(texto, plantilla=True))


class ReglaRutasLocales(Base):
    def test_dispara_con_rutas_personales(self):
        for ruta in (RUTA_UNIX, RUTA_LINUX, "C:\\proyectos\\tienda"):
            self.assertDispara("rutas-locales", self.auditar(BUENO + "- El proyecto está en " + ruta + "\n"))

    def test_dispara_dentro_de_un_bloque_de_codigo(self):
        texto = BUENO + VALLA + "bash\ncd " + RUTA_UNIX + "\n" + VALLA + "\n"
        self.assertDispara("rutas-locales", self.auditar(texto))

    def test_no_dispara_con_rutas_relativas_ni_del_directorio_de_usuario(self):
        texto = BUENO + "- Mira `src/app.ts`, `/api/v1/orders` y `~/.claude/CLAUDE.md`.\n"
        self.assertNoDispara("rutas-locales", self.auditar(texto))


class ReglaEnfasis(Base):
    def test_admite_dos_marcas(self):
        texto = BUENO + "- IMPORTANTE: las migraciones no se editan.\n- NUNCA ejecutes nada contra producción.\n"
        self.assertNoDispara("enfasis", self.auditar(texto))

    def test_dispara_a_partir_de_la_tercera(self):
        texto = BUENO + "IMPORTANTE: lee esto. NUNCA borres tests!!! SIEMPRE pregunta. NO TOQUES LA BASE.\n"
        resultado = self.auditar(texto)
        marcas = [h for h in resultado["hallazgos"] if h["regla"] == "enfasis"]
        self.assertEqual(len(marcas), 3)
        self.assertEqual(resultado["desglose"]["enfasis"], 6)

    def test_no_cuenta_siglas_ni_codigo(self):
        texto = BUENO + "- La API REST devuelve JSON por HTTP.\n- Sin `DELETE` ni `NEVER` en SQL.\n" \
                + VALLA + "sql\nIMPORTANT NEVER ALWAYS MUST\n" + VALLA + "\n"
        self.assertNoDispara("enfasis", self.auditar(texto))


class ReglaDuplicadas(Base):
    def test_dispara_con_una_linea_repetida(self):
        linea = "- Los servicios no importan nada de la capa de rutas.\n"
        resultado = self.auditar(BUENO + linea + "\n" + linea)
        duplicadas = [h for h in resultado["hallazgos"] if h["regla"] == "duplicadas"]
        self.assertEqual(len(duplicadas), 1)
        self.assertIn("línea", duplicadas[0]["mensaje"])

    def test_ignora_mayusculas_espacios_y_vinetas(self):
        texto = BUENO + "- Los servicios no importan nada de la capa de rutas.\n* los servicios  no importan nada de la capa de rutas.\n"
        self.assertDispara("duplicadas", self.auditar(texto))

    def test_no_dispara_con_lineas_cortas_ni_con_codigo(self):
        texto = BUENO + "- Sin red.\n- Sin red.\n" + VALLA + "bash\npnpm run una-tarea-larga-de-ejemplo\npnpm run una-tarea-larga-de-ejemplo\n" + VALLA + "\n"
        self.assertNoDispara("duplicadas", self.auditar(texto))


class ReglaRutasInexistentes(Base):
    def preparar_repo(self):
        for ruta in ("src/shared/errors.ts", "src/modules/orders/orders.service.ts", "migrations/001.sql",
                     "pnpm-lock.yaml", "config/app/settings.toml"):
            self.escribir(ruta, "x\n")

    def test_dispara_con_una_ruta_que_no_existe(self):
        self.preparar_repo()
        resultado = self.auditar(BUENO + "- Los modelos están en `src/models/order.ts` y en `docs/adr/`.\n", raiz=self.tmp)
        rutas = [h["mensaje"] for h in resultado["hallazgos"] if h["regla"] == "rutas-inexistentes"]
        self.assertEqual(len(rutas), 2)

    def test_no_dispara_si_las_rutas_existen(self):
        self.preparar_repo()
        resultado = self.auditar(BUENO + "- La configuración está en `settings.toml`.\n", raiz=self.tmp)
        self.assertNoDispara("rutas-inexistentes", resultado)
        self.assertEqual(resultado["puntuacion"], 100)

    def test_no_dispara_sin_raiz(self):
        self.assertNoDispara("rutas-inexistentes", self.auditar(BUENO + "- Mira `src/no/existe.ts`.\n"))

    def test_no_confunde_ramas_tipos_ni_ficheros_de_entorno(self):
        self.preparar_repo()
        texto = BUENO + "- Ramas `feature/login`, tipo `application/json`, fichero `.env`, patrón `*.test.ts`, módulo `node:fs/promises`.\n"
        self.assertNoDispara("rutas-inexistentes", self.auditar(texto, raiz=self.tmp))


class ReglaImportacionEnAgents(Base):
    def test_dispara_en_agents(self):
        self.assertDispara("importacion-en-agents", self.auditar(BUENO + "\n@docs/reglas.md\n"))

    def test_no_dispara_en_claude_ni_entre_comillas_invertidas(self):
        self.assertNoDispara("importacion-en-agents", self.auditar(BUENO + "\n@docs/reglas.md\n", nombre="CLAUDE.md"))
        self.assertNoDispara("importacion-en-agents", self.auditar(BUENO + "- Lee `@docs/reglas.md` o escribe a @equipo.\n"))


class ReglasDePareja(Base):
    def pareja(self, claude, directorio_claude=""):
        agents = self.escribir("AGENTS.md", BUENO)
        ruta_claude = self.escribir(os.path.join(directorio_claude, "CLAUDE.md"), claude)
        resultados = auditor.auditar([agents, ruta_claude])
        return resultados[0], resultados[1]

    def test_claude_sin_importacion_dispara(self):
        agents, claude = self.pareja("# Proyecto\n\n- Para cambios grandes, propón un plan antes de editar.\n")
        self.assertDispara("claude-sin-importacion", claude)
        self.assertEqual(agents["puntuacion"], 100)

    def test_claude_con_importacion_no_dispara(self):
        _, claude = self.pareja(leer_caso("claude-con-importacion.md"))
        self.assertEqual(claude["hallazgos"], [])
        self.assertEqual(claude["tipo"], "importador")

    def test_no_dispara_si_estan_en_directorios_distintos(self):
        _, claude = self.pareja("# Proyecto\n\n- Para cambios grandes, propón un plan.\n", directorio_claude="otro")
        self.assertNoDispara("claude-sin-importacion", claude)

    def test_contenido_duplicado_dispara(self):
        _, claude = self.pareja(leer_caso("claude-duplicado.md"))
        repetidas = [h for h in claude["hallazgos"] if h["regla"] == "duplicado-entre-ficheros"]
        self.assertEqual(len(repetidas), 3)
        self.assertDispara("claude-sin-importacion", claude)

    def test_contenido_propio_no_dispara(self):
        _, claude = self.pareja(leer_caso("claude-con-importacion.md"))
        self.assertNoDispara("duplicado-entre-ficheros", claude)


class TiposDeFichero(Base):
    def test_un_claude_que_importa_no_necesita_secciones(self):
        resultado = self.auditar(leer_caso("claude-con-importacion.md"), nombre="CLAUDE.md")
        self.assertEqual((resultado["tipo"], resultado["puntuacion"]), ("importador", 100))

    def test_un_claude_sin_importacion_se_trata_como_proyecto(self):
        resultado = self.auditar("# Proyecto\n\n- Una regla cualquiera del proyecto.\n", nombre="CLAUDE.md")
        self.assertEqual(resultado["tipo"], "proyecto")
        self.assertDispara("sin-comandos", resultado)

    def test_locales_y_personales(self):
        texto = "# Notas\n\n- La API local escucha en el puerto 3000.\n"
        self.assertEqual(self.auditar(texto, nombre="CLAUDE.local.md")["tipo"], "local")
        self.assertEqual(self.auditar(texto, nombre="CLAUDE.personal.md")["tipo"], "personal")
        self.assertEqual(self.auditar(texto, nombre="CLAUDE.local.md")["puntuacion"], 100)

    def test_regla_por_rutas(self):
        texto = "---\npaths:\n  - \"**/*.test.ts\"\n---\n\n# Tests\n\n- Busca los elementos por rol.\n"
        resultado = self.auditar(texto, nombre="tests.md")
        self.assertEqual((resultado["tipo"], resultado["puntuacion"]), ("regla", 100))

    def test_anidado_cuando_hay_raiz_y_esta_en_una_subcarpeta(self):
        texto = "# Tests\n\n- Los datos de prueba salen de las fábricas de este directorio.\n"
        resultado = self.auditar(texto, nombre=os.path.join("tests", "AGENTS.md"), raiz=self.tmp)
        self.assertEqual((resultado["tipo"], resultado["puntuacion"]), ("anidado", 100))


class Puntuacion(Base):
    def test_nunca_baja_de_cero(self):
        self.assertEqual(self.auditar(MALO + ("\n" + CLAVE_AWS) * 5)["puntuacion"], 0)

    def test_el_desglose_suma_lo_que_falta_hasta_cien(self):
        resultado = self.auditar(BUENO + "- Escribe código limpio.\n- Despliegue en <plataforma-de-despliegue>.\n")
        self.assertEqual(resultado["desglose"], {"frases-vagas": 4, "marcadores": 3})
        self.assertEqual(resultado["puntuacion"], 100 - sum(resultado["desglose"].values()))

    def test_cada_regla_tiene_tope_y_puntos_coherentes(self):
        for regla in auditor.REGLAS + auditor.REGLAS_DE_PAREJA:
            self.assertGreaterEqual(regla.tope, regla.puntos)
            self.assertLessEqual(regla.tope, 100)
        self.assertEqual(len(auditor.REGLAS) + len(auditor.REGLAS_DE_PAREJA), 16)


class EntradasLimite(Base):
    def test_una_sola_linea_enorme_no_bloquea(self):
        contenido = ("`<a` ``b`` <c-d> " * 250000).encode("utf-8")
        inicio = time.time()
        resultado = self.auditar(contenido, binario=True)
        self.assertLess(time.time() - inicio, 20)
        self.assertTrue(resultado["analisis_parcial"])
        self.assertDispara("tamano", resultado)

    def test_un_fichero_de_muchas_lineas_no_bloquea(self):
        contenido = ("- `npm run x` IMPORTANTE <marcador-pendiente> clave=valor1234 `a/b.ts`\n" * 60000).encode("utf-8")
        inicio = time.time()
        resultado = self.auditar(contenido, binario=True, raiz=self.tmp)
        self.assertLess(time.time() - inicio, 30)
        self.assertEqual(resultado["lineas"], 60000)
        self.assertEqual(resultado["puntuacion"], 0)

    def test_bytes_arbitrarios(self):
        resultado = self.auditar(bytes(range(256)) * 200, binario=True)
        self.assertDispara("codificacion", resultado)

    def test_valla_y_comentario_sin_cerrar(self):
        self.assertIsInstance(self.auditar(BUENO + VALLA + "bash\nnpm test\n")["puntuacion"], int)
        self.assertIsInstance(self.auditar(BUENO + "<!-- sin cerrar\n- Escribe código limpio.\n")["puntuacion"], int)

    def test_una_valla_de_cuatro_acentos_contiene_a_una_de_tres(self):
        texto = BUENO + "`" * 4 + "markdown\n" + VALLA + "bash\nEscribe código limpio\n" + VALLA + "\n" + "`" * 4 + "\n"
        self.assertNoDispara("frases-vagas", self.auditar(texto))

    def test_fragmentos_de_codigo_con_dos_acentos(self):
        fragmentos = auditor.fragmentos_de_codigo("usa ``a ` b`` y `c` pero no `d")
        self.assertEqual([f[2] for f in fragmentos], ["a ` b", "c"])


class LineaDeComandos(Base):
    def ejecutar(self, *argumentos):
        proceso = subprocess.run([sys.executable, SCRIPT] + list(argumentos), stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, universal_newlines=True, encoding="utf-8")
        return proceso.returncode, proceso.stdout, proceso.stderr

    def test_sale_con_cero_si_aprueba(self):
        codigo, salida, _ = self.ejecutar(self.escribir("AGENTS.md", BUENO))
        self.assertEqual(codigo, 0)
        self.assertIn("100/100", salida)
        self.assertIn("aprobado", salida)

    def test_sale_con_uno_si_suspende_y_dice_como_arreglarlo(self):
        codigo, salida, _ = self.ejecutar(self.escribir("AGENTS.md", MALO))
        self.assertEqual(codigo, 1)
        self.assertIn("suspenso", salida)
        self.assertIn("Arreglo:", salida)
        self.assertIn("línea", salida)

    def test_sale_con_dos_si_el_uso_es_incorrecto(self):
        bueno = self.escribir("AGENTS.md", BUENO)
        casos = ([], [os.path.join(self.tmp, "no-existe.md")], [self.tmp], ["--opcion-inventada", bueno],
                 ["--minimo", "150", bueno], ["--minimo", "abc", bueno], ["--raiz", os.path.join(self.tmp, "nada"), bueno])
        for argumentos in casos:
            codigo, _, error = self.ejecutar(*argumentos)
            self.assertEqual(codigo, 2, argumentos)
            self.assertTrue(error.strip(), argumentos)

    def test_minimo_cambia_el_resultado(self):
        ruta = self.escribir("AGENTS.md", BUENO + "- Escribe código limpio.\n")
        self.assertEqual(self.ejecutar("--minimo", "96", ruta)[0], 0)
        self.assertEqual(self.ejecutar("--minimo", "97", ruta)[0], 1)

    def test_plantilla(self):
        ruta = self.escribir("AGENTS.md", BUENO + "- Despliegue en <plataforma-de-despliegue>.\n")
        self.assertEqual(self.ejecutar("--minimo", "100", ruta)[0], 1)
        self.assertEqual(self.ejecutar("--minimo", "100", "--plantilla", ruta)[0], 0)

    def test_json(self):
        bueno = self.escribir("AGENTS.md", BUENO)
        malo = self.escribir(os.path.join("otro", "AGENTS.md"), MALO)
        codigo, salida, _ = self.ejecutar("--json", bueno, malo)
        informe = json.loads(salida)
        self.assertEqual(codigo, 1)
        self.assertFalse(informe["aprobado"])
        self.assertEqual([f["aprobado"] for f in informe["ficheros"]], [True, False])
        self.assertEqual(set(informe["ficheros"][1]["hallazgos"][0]), {"regla", "gravedad", "linea", "mensaje", "arreglo", "puntos"})

    def test_reglas_y_ayuda(self):
        codigo, salida, _ = self.ejecutar("--reglas")
        self.assertEqual(codigo, 0)
        for regla in auditor.REGLAS + auditor.REGLAS_DE_PAREJA:
            self.assertIn(regla.id, salida)
        self.assertEqual(self.ejecutar("--help")[0], 0)

    def test_main_en_proceso(self):
        ruta = self.escribir("AGENTS.md", BUENO)
        with redirect_stdout(io.StringIO()) as salida, redirect_stderr(io.StringIO()):
            self.assertEqual(auditor.main([ruta]), 0)
            with self.assertRaises(SystemExit) as error:
                auditor.main([])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Resumen: 1 ficheros auditados", salida.getvalue())


class PlantillasDelProducto(unittest.TestCase):
    """Las plantillas que se entregan tienen que aprobar su propio auditor."""

    def rutas(self, patron):
        encontradas = sorted(glob.glob(os.path.join(PRODUCTO, *patron.split("/"))))
        self.assertTrue(encontradas, "no hay ficheros para %s" % patron)
        return encontradas

    def test_hay_doce_stacks_y_cuatro_anidadas(self):
        self.assertEqual(len(self.rutas("plantillas/stacks/*/AGENTS.md")), 12)
        self.assertEqual(len(self.rutas("plantillas/anidadas/*/AGENTS.md")), 4)

    def test_las_plantillas_de_agents_aprueban_con_85(self):
        rutas = self.rutas("plantillas/base/AGENTS.*.md") + self.rutas("plantillas/stacks/*/AGENTS.md") \
            + self.rutas("plantillas/anidadas/*/AGENTS.md")
        for resultado in auditor.auditar(rutas, plantilla=True):
            self.assertGreaterEqual(resultado["puntuacion"], 85, resultado["fichero"])

    def test_el_resto_de_plantillas_aprueba_con_85(self):
        rutas = self.rutas("plantillas/base/CLAUDE*.md") + self.rutas("plantillas/reglas-claude/*.md")
        for resultado in auditor.auditar(rutas, plantilla=True):
            self.assertGreaterEqual(resultado["puntuacion"], 85, resultado["fichero"])

    def test_las_plantillas_de_stack_tienen_entre_70_y_150_lineas(self):
        for resultado in auditor.auditar(self.rutas("plantillas/stacks/*/AGENTS.md"), plantilla=True):
            self.assertTrue(70 <= resultado["lineas"] <= 150, "%s: %d" % (resultado["fichero"], resultado["lineas"]))

    def test_el_ejemplo_antes_suspende_y_el_despues_aprueba(self):
        antes, despues = auditor.auditar(self.rutas("ejemplos/antes-despues/AGENTS.antes.md")
                                         + self.rutas("ejemplos/antes-despues/AGENTS.despues.md"))
        self.assertLess(antes["puntuacion"], 70)
        self.assertGreaterEqual(despues["puntuacion"], 90)


if __name__ == "__main__":
    unittest.main(verbosity=1)
