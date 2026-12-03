"""HU-04: Como usuario quiero editar un juego para corregir su información."""
import pytest

from tests.datos import JUEGOS_BASE

pytestmark = pytest.mark.HU04

ORIGINAL = JUEGOS_BASE[2]  # Celeste


def test_HU04_actualizar_camino_feliz(sesion, formulario_page, sembrar):
    """Camino feliz: el formulario carga los datos actuales y los cambios se reflejan en el listado."""
    sembrar([ORIGINAL])
    sesion.abrir_pagina().editar(ORIGINAL["titulo"])
    assert formulario_page.encabezado() == "Editar juego"
    assert formulario_page.valor_de("titulo") == "Celeste"
    formulario_page.completar(titulo="Celeste (edición revisada)", horas="15").guardar()
    assert sesion.mensaje_exito() == "Juego actualizado correctamente."
    assert sesion.titulos() == ["Celeste (edición revisada)"]
    assert sesion.datos_de("Celeste (edición revisada)")["horas"] == "15"


def test_HU04_actualizar_negativo_titulo_vacio(sesion, formulario_page, sembrar):
    """Negativa: borrar el título impide guardar y el juego conserva sus datos."""
    sembrar([ORIGINAL])
    sesion.abrir_pagina().editar(ORIGINAL["titulo"])
    formulario_page.completar(titulo="").guardar()
    assert formulario_page.error_de("titulo") == "El título es obligatorio."
    assert sesion.abrir_pagina().titulos() == ["Celeste"]


def test_HU04_actualizar_negativo_duplicado_con_otro_juego(sesion, formulario_page, sembrar):
    """Negativa: no se puede renombrar un juego con el título+desarrollador de otro existente."""
    otro = JUEGOS_BASE[1]
    sembrar([ORIGINAL, otro])
    sesion.abrir_pagina().editar(ORIGINAL["titulo"])
    formulario_page.completar(titulo=otro["titulo"], desarrollador=otro["desarrollador"]).guardar()
    assert formulario_page.error_general() == "Ya existe un juego con ese título y desarrollador."


@pytest.mark.parametrize("longitud, valido", [(100, True), (101, False)],
                         ids=["titulo_100_caracteres_aceptado", "titulo_101_caracteres_rechazado"])
def test_HU04_actualizar_limite_longitud_titulo(sesion, formulario_page, sembrar, longitud, valido):
    """Límite: al editar, el título admite hasta 100 caracteres; 101 se rechaza."""
    sembrar([ORIGINAL])
    titulo = "E" * longitud
    sesion.abrir_pagina().editar(ORIGINAL["titulo"])
    formulario_page.completar(titulo=titulo).guardar()
    if valido:
        assert sesion.titulos() == [titulo]
    else:
        assert formulario_page.error_de("titulo") == "El título no puede superar 100 caracteres."


@pytest.mark.parametrize("horas, valido", [(1, True), (0, False), (500, True), (501, False)],
                         ids=["horas_1_minimo_aceptado", "horas_0_rechazado",
                              "horas_500_maximo_aceptado", "horas_501_rechazado"])
def test_HU04_actualizar_limite_horas(sesion, formulario_page, sembrar, horas, valido):
    """Límite: las horas deben estar entre 1 y 500."""
    sembrar([ORIGINAL])
    sesion.abrir_pagina().editar(ORIGINAL["titulo"])
    formulario_page.completar(horas=horas).guardar()
    if valido:
        assert sesion.datos_de("Celeste")["horas"] == str(horas)
    else:
        assert formulario_page.hay_error_en("horas")
