from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class FormularioJuegoPage(BasePage):
    """Formulario compartido por 'Nuevo juego' y 'Editar juego'."""

    ENCABEZADO = (By.ID, "titulo-formulario")
    BOTON_GUARDAR = (By.ID, "btn-guardar")
    BOTON_CANCELAR = (By.ID, "btn-cancelar")
    ERROR_GENERAL = (By.ID, "error-general")

    CAMPOS = {c: (By.ID, c) for c in ("titulo", "desarrollador", "anio", "horas")}

    def abrir_nuevo(self):
        self.abrir("/juegos/nuevo")
        return self

    def encabezado(self):
        return self.texto(self.ENCABEZADO)

    def valor_de(self, campo):
        return self.valor(self.CAMPOS[campo])

    def completar(self, titulo=None, desarrollador=None, anio=None, horas=None):
        """Escribe solo los campos que no sean None (permite dejar uno vacío con '')."""
        for campo, valor in (("titulo", titulo), ("desarrollador", desarrollador), ("anio", anio), ("horas", horas)):
            if valor is not None:
                self.escribir(self.CAMPOS[campo], valor)
        return self

    def guardar(self):
        self.clic(self.BOTON_GUARDAR)
        return self

    def completar_y_guardar(self, titulo, desarrollador, anio, horas):
        return self.completar(titulo, desarrollador, anio, horas).guardar()

    def cancelar(self):
        self.clic(self.BOTON_CANCELAR)

    # ---- errores de validación
    def error_de(self, campo):
        return self.texto((By.ID, f"error-{campo}"))

    def hay_error_en(self, campo):
        return self.existe((By.ID, f"error-{campo}"))

    def error_general(self):
        return self.texto(self.ERROR_GENERAL)

    def hay_error_general(self):
        return self.existe(self.ERROR_GENERAL)
