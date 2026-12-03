"""HU-02: Como usuario autenticado quiero registrar un juego para mantener mi colección."""
import pytest

from tests.datos import ANIO_ACTUAL, JUEGO_NUEVO, JUEGOS_BASE

pytestmark = pytest.mark.HU02

L = JUEGO_NUEVO


def test_HU02_crear_camino_feliz(sesion, formulario_page):
    """Camino feliz: un juego con datos válidos se guarda y aparece en el listado."""
    sesion.ir_a_nuevo()
    formulario_page.completar_y_guardar(L["titulo"], L["desarrollador"], L["anio"], L["horas"])
    assert sesion.mensaje_exito() == "Juego creado correctamente."
    assert L["titulo"] in sesion.titulos()
    assert sesion.total_juegos() == 1
    assert sesion.datos_de(L["titulo"])["desarrollador"] == L["desarrollador"]


def test_HU02_crear_negativo_titulo_vacio(sesion, formulario_page, driver):
    """Negativa: sin título no se guarda y se muestra el error del campo."""
    sesion.ir_a_nuevo()
    formulario_page.completar_y_guardar("", L["desarrollador"], L["anio"], L["horas"])
    assert formulario_page.error_de("titulo") == "El título es obligatorio."
    assert "/juegos/nuevo" in driver.current_url
    assert sesion.abrir_pagina().total_juegos() == 0


def test_HU02_crear_negativo_juego_duplicado(sesion, formulario_page, sembrar):
    """Negativa: no se permite repetir título + desarrollador (sin distinguir mayúsculas)."""
    base = JUEGOS_BASE[0]
    sembrar([base])
    sesion.abrir_pagina().ir_a_nuevo()
    formulario_page.completar_y_guardar(base["titulo"].upper(), base["desarrollador"], 2000, 100)
    assert formulario_page.error_general() == "Ya existe un juego con ese título y desarrollador."
    assert sesion.abrir_pagina().total_juegos() == 1


def test_HU02_crear_negativo_anio_no_numerico(sesion, formulario_page):
    """Negativa: el año debe ser un número entero."""
    sesion.ir_a_nuevo()
    formulario_page.completar_y_guardar(L["titulo"], L["desarrollador"], "abcd", L["horas"])
    assert formulario_page.error_de("anio") == "El año debe ser un número entero."


@pytest.mark.parametrize("longitud, valido", [(100, True), (101, False)],
                         ids=["titulo_100_caracteres_aceptado", "titulo_101_caracteres_rechazado"])
def test_HU02_crear_limite_longitud_titulo(sesion, formulario_page, longitud, valido):
    """Límite: el título admite hasta 100 caracteres; 101 se rechaza."""
    titulo = "T" * longitud
    sesion.ir_a_nuevo()
    formulario_page.completar_y_guardar(titulo, L["desarrollador"], L["anio"], L["horas"])
    if valido:
        assert titulo in sesion.titulos()
    else:
        assert formulario_page.error_de("titulo") == "El título no puede superar 100 caracteres."


@pytest.mark.parametrize("anio, valido", [(1980, True), (1979, False), (ANIO_ACTUAL, True), (ANIO_ACTUAL + 1, False)],
                         ids=["anio_1980_minimo_aceptado", "anio_1979_rechazado",
                              "anio_actual_aceptado", "anio_futuro_rechazado"])
def test_HU02_crear_limite_anio(sesion, formulario_page, anio, valido):
    """Límite: el año debe estar entre 1980 y el año en curso."""
    sesion.ir_a_nuevo()
    formulario_page.completar_y_guardar(L["titulo"], L["desarrollador"], anio, L["horas"])
    if valido:
        assert L["titulo"] in sesion.titulos()
    else:
        assert formulario_page.hay_error_en("anio")
