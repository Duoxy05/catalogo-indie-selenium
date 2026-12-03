from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    RUTA = "/login"

    USUARIO = (By.ID, "usuario")
    CLAVE = (By.ID, "clave")
    BOTON_LOGIN = (By.ID, "btn-login")
    MENSAJE_ERROR = (By.ID, "mensaje-error")

    def abrir_pagina(self):
        self.abrir(self.RUTA)
        return self

    def iniciar_sesion(self, usuario, clave):
        self.escribir(self.USUARIO, usuario)
        self.escribir(self.CLAVE, clave)
        self.clic(self.BOTON_LOGIN)
        return self

    def mensaje_error(self):
        return self.texto(self.MENSAJE_ERROR)

    def valor_usuario(self):
        return self.valor(self.USUARIO)
