"""HU-05: Como usuario quiero eliminar un juego para mantener mi colección ordenada."""
import pytest

from tests.datos import JUEGOS_BASE

pytestmark = pytest.mark.HU05


def test_HU05_eliminar_camino_feliz_confirmando(sesion, sembrar):
    """Camino feliz: al confirmar el diálogo, el juego desaparece del listado."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina().eliminar("Undertale", confirmar=True)
    assert sesion.mensaje_exito() == "Juego eliminado correctamente."
    assert "Undertale" not in sesion.titulos()
    assert sesion.total_juegos() == 2


def test_HU05_eliminar_negativo_cancelando(sesion, sembrar):
    """Negativa: si se cancela el diálogo de confirmación, el juego NO se elimina."""
    sembrar(JUEGOS_BASE)
    sesion.abrir_pagina().eliminar("Undertale", confirmar=False)
    assert "Undertale" in sesion.titulos()
    assert sesion.total_juegos() == 3
    assert not sesion.hay_mensaje_exito()


def test_HU05_eliminar_limite_ultimo_juego(sesion, sembrar):
    """Límite: al eliminar el único juego, el listado queda vacío con su mensaje."""
    sembrar([JUEGOS_BASE[0]])
    sesion.abrir_pagina().eliminar(JUEGOS_BASE[0]["titulo"], confirmar=True)
    assert sesion.total_juegos() == 0
    assert sesion.mensaje_sin_resultados() == "No hay juegos registrados todavía."
