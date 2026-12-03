"""HU-03: Como usuario quiero ver y buscar mis juegos para encontrarlos rápido."""
import pytest

from tests.datos import JUEGOS_BASE

pytestmark = pytest.mark.HU03


def test_HU03_leer_camino_feliz_lista_todos(sesion, sembrar):
    """Camino feliz: el listado muestra todos los juegos registrados."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina()
    assert sesion.total_juegos() == 3
    assert sesion.titulos() == [l["titulo"] for l in JUEGOS_BASE]
    assert sesion.datos_de("Celeste") == {"titulo": "Celeste", "desarrollador": "Maddy Makes Games",
                                           "anio": "2018", "horas": "12"}


def test_HU03_leer_camino_feliz_buscar_por_titulo_y_desarrollador(sesion, sembrar):
    """Camino feliz: la búsqueda filtra por título o por desarrollador."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina()
    assert sesion.buscar("celeste").titulos() == ["Celeste"]
    assert sesion.buscar("tobyfox").titulos() == ["Undertale"]


def test_HU03_leer_negativo_busqueda_sin_coincidencias(sesion, sembrar):
    """Negativa: una búsqueda sin coincidencias muestra el mensaje y cero resultados."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina().buscar("zzzz-no-existe")
    assert sesion.mensaje_sin_resultados() == "No se encontraron juegos para «zzzz-no-existe»."
    assert sesion.titulos() == []


def test_HU03_leer_limite_lista_vacia(sesion):
    """Límite: con cero juegos se muestra el mensaje de lista vacía."""
    sesion.abrir_pagina()
    assert sesion.total_juegos() == 0
    assert sesion.mensaje_sin_resultados() == "No hay juegos registrados todavía."


@pytest.mark.parametrize("texto", ["%", "_", "' OR '1'='1", "x" * 200],
                         ids=["comodin_porcentaje", "comodin_guion_bajo", "inyeccion_sql", "texto_200_caracteres"])
def test_HU03_leer_limite_busquedas_especiales(sesion, sembrar, texto):
    """Límite: comodines, intento de inyección SQL y textos largos se tratan como texto literal."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina().buscar(texto)
    assert sesion.titulos() == []
    assert "No se encontraron juegos" in sesion.mensaje_sin_resultados()
