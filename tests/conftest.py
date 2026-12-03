"""Fixtures: servidor Flask, navegador, Page Objects y capturas automáticas."""
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.formulario_page import FormularioJuegoPage
from pages.juegos_page import JuegosPage
from pages.login_page import LoginPage
from tests.datos import CLAVE_VALIDA, USUARIO_VALIDO
from tests.reporte_html import Resultado, generar_reporte

RAIZ = Path(__file__).resolve().parent.parent
CAPTURAS = RAIZ / "capturas"
PUERTO = int(os.getenv("APP_PORT", "5055"))
URL_BASE = f"http://127.0.0.1:{PUERTO}"


# ----------------------------------------------------------------- utilidades HTTP
def _post(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else b""
    peticion = urllib.request.Request(URL_BASE + ruta, data=datos, method="POST",
                                      headers={"Content-Type": "application/json"})
    urllib.request.urlopen(peticion, timeout=5).read()


# ----------------------------------------------------------------- reporte
TITULO_REPORTE = "Reporte de pruebas automatizadas - Catálogo de juegos indie (Selenium)"
RUTA_REPORTE = RAIZ / "reportes" / "reporte_pruebas.html"
RESULTADOS = {}          # nodeid -> Resultado
TIEMPO = {"inicio": None, "t0": 0.0}


def pytest_sessionstart(session):
    CAPTURAS.mkdir(exist_ok=True)
    for vieja in CAPTURAS.glob("*.png"):
        vieja.unlink()
    TIEMPO["inicio"], TIEMPO["t0"] = datetime.now(), time.time()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Al terminar cada escenario: captura de pantalla + registro para el reporte HTML."""
    resultado = yield
    reporte = resultado.get_result()
    descripcion = (item.function.__doc__ or "").strip()
    nombre = item.name

    if reporte.when == "setup" and reporte.failed:           # error al preparar la prueba
        RESULTADOS[item.nodeid] = Resultado(item.nodeid, nombre, descripcion, "error",
                                            reporte.duration, "", str(reporte.longrepr)[-1800:])
        return
    if reporte.when != "call":
        return

    captura_b64 = ""
    driver = item.funcargs.get("driver")
    if driver is not None:
        estado_txt = "PASSED" if reporte.passed else "FAILED"
        try:
            try:   # si quedó un cuadro de diálogo abierto (p. ej. un confirm) lo cerramos para poder capturar
                driver.switch_to.alert.dismiss()
            except Exception:
                pass
            captura_b64 = driver.get_screenshot_as_base64()
            seguro = re.sub(r"[^\w\-]+", "_", nombre)
            archivo = CAPTURAS / f"{seguro}_{estado_txt}.png"
            archivo.write_bytes(base64.b64decode(captura_b64))
        except Exception as error:   # la captura nunca debe romper la ejecución
            print(f"No se pudo capturar pantalla: {error}")

    RESULTADOS[item.nodeid] = Resultado(
        item.nodeid, nombre, descripcion, "passed" if reporte.passed else "failed",
        reporte.duration, captura_b64, "" if reporte.passed else str(reporte.longrepr)[-1800:])


def pytest_sessionfinish(session, exitstatus):
    if not RESULTADOS:
        return
    generar_reporte(list(RESULTADOS.values()), RUTA_REPORTE, TITULO_REPORTE,
                    TIEMPO["inicio"], time.time() - TIEMPO["t0"])
    print(f"\nReporte HTML generado en: {RUTA_REPORTE}")


# ----------------------------------------------------------------- servidor y navegador
@pytest.fixture(scope="session")
def servidor(tmp_path_factory):
    """Levanta la app Flask con una base de datos temporal solo para las pruebas."""
    entorno = os.environ.copy()
    entorno.update(APP_ENV="test", APP_PORT=str(PUERTO),
                   JUEGOS_DB=str(tmp_path_factory.mktemp("db") / "pruebas.db"))
    proceso = subprocess.Popen([sys.executable, str(RAIZ / "app.py")], cwd=RAIZ, env=entorno,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    limite = time.time() + 20
    while time.time() < limite:
        try:
            urllib.request.urlopen(URL_BASE + "/login", timeout=1).read()
            break
        except Exception:
            time.sleep(0.3)
    else:
        proceso.kill()
        pytest.exit("La aplicación Flask no arrancó a tiempo", returncode=2)
    yield URL_BASE
    proceso.terminate()


@pytest.fixture(autouse=True)
def base_limpia(servidor):
    """Cada prueba empieza con la tabla de juegos vacía."""
    _post("/__test__/reset")


@pytest.fixture
def base_url(servidor):
    return servidor


@pytest.fixture
def driver():
    opciones = Options()
    if os.getenv("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,900")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_experimental_option("excludeSwitches", ["enable-logging"])
    navegador = webdriver.Chrome(options=opciones)   # Selenium Manager descarga el chromedriver
    yield navegador
    navegador.quit()


@pytest.fixture
def sembrar(base_url):
    """Inserta juegos directamente en la base (atajo para preparar datos, no es parte de lo que se prueba)."""
    def _sembrar(juegos):
        _post("/__test__/seed", juegos)
    return _sembrar


# ----------------------------------------------------------------- Page Objects
@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def formulario_page(driver, base_url):
    return FormularioJuegoPage(driver, base_url)


@pytest.fixture
def sesion(driver, base_url, login_page):
    """Inicia sesión por la interfaz y devuelve la página de juegos ya abierta."""
    login_page.abrir_pagina().iniciar_sesion(USUARIO_VALIDO, CLAVE_VALIDA)
    juegos = JuegosPage(driver, base_url)
    juegos.texto_bienvenida()  # espera a que cargue /juegos
    return juegos
