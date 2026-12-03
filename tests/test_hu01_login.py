"""HU-01: Como usuario quiero iniciar sesión para acceder al sistema."""
import pytest

from pages.juegos_page import JuegosPage
from tests.datos import CLAVE_VALIDA, USUARIO_VALIDO

pytestmark = pytest.mark.HU01


def test_HU01_login_camino_feliz(login_page, driver, base_url):
    """Camino feliz: credenciales válidas llevan al listado de juegos."""
    login_page.abrir_pagina().iniciar_sesion(USUARIO_VALIDO, CLAVE_VALIDA)
    juegos = JuegosPage(driver, base_url)
    assert "Bienvenido, admin" in juegos.texto_bienvenida()
    assert driver.current_url.endswith("/juegos")


def test_HU01_login_negativo_clave_incorrecta(login_page, driver):
    """Negativa: contraseña incorrecta muestra error y no entra."""
    login_page.abrir_pagina().iniciar_sesion(USUARIO_VALIDO, "ClaveMala123")
    assert login_page.mensaje_error() == "Usuario o contraseña incorrectos."
    assert driver.current_url.endswith("/login")


def test_HU01_login_negativo_campos_vacios(login_page, driver):
    """Negativa: enviar el formulario vacío exige usuario y contraseña."""
    login_page.abrir_pagina().iniciar_sesion("", "")
    assert login_page.mensaje_error() == "Usuario y contraseña son obligatorios."
    assert driver.current_url.endswith("/login")


def test_HU01_login_negativo_acceso_sin_sesion(driver, base_url):
    """Negativa: abrir /juegos sin haber iniciado sesión redirige al login."""
    JuegosPage(driver, base_url).abrir_pagina()
    assert driver.current_url.endswith("/login")


def test_HU01_login_limite_usuario_maximo_50_caracteres(login_page):
    """Límite: el campo usuario acepta como máximo 50 caracteres."""
    login_page.abrir_pagina()
    login_page.escribir(login_page.USUARIO, "a" * 80)
    assert len(login_page.valor_usuario()) == 50


def test_HU01_login_limite_clave_muy_larga_no_rompe(login_page, driver):
    """Límite: una contraseña de 1000 caracteres se rechaza con mensaje, sin error del servidor."""
    login_page.abrir_pagina().iniciar_sesion(USUARIO_VALIDO, "x" * 1000)
    assert login_page.mensaje_error() == "Usuario o contraseña incorrectos."
