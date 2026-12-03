from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.formulario_page import FormularioJuegoPage


class JuegosPage(BasePage):
    RUTA = "/juegos"

    BIENVENIDA = (By.ID, "bienvenida")
    BOTON_LOGOUT = (By.ID, "btn-logout")
    BOTON_NUEVO = (By.ID, "btn-nuevo")
    BUSCADOR = (By.ID, "q")
    BOTON_BUSCAR = (By.ID, "btn-buscar")
    TOTAL = (By.ID, "total-juegos")
    TABLA = (By.ID, "tabla-juegos")
    SIN_RESULTADOS = (By.ID, "sin-resultados")
    MENSAJE_EXITO = (By.ID, "mensaje-exito")
    FILAS = (By.CSS_SELECTOR, "tr.fila-juego")

    def abrir_pagina(self):
        self.abrir(self.RUTA)
        return self

    # ---- lecturas
    def texto_bienvenida(self):
        return self.texto(self.BIENVENIDA)

    def total_juegos(self):
        return int(self.texto(self.TOTAL))

    def _esperar_listado(self):
        """Espera a que la página muestre la tabla o el mensaje de lista vacía."""
        self.wait.until(lambda d: d.find_elements(*self.TABLA) or d.find_elements(*self.SIN_RESULTADOS))

    def titulos(self):
        self._esperar_listado()
        return [f.find_element(By.CSS_SELECTOR, ".col-titulo").text.strip()
                for f in self.driver.find_elements(*self.FILAS)]

    def datos_de(self, titulo):
        fila = self._fila(titulo)
        return {
            "titulo": fila.find_element(By.CSS_SELECTOR, ".col-titulo").text.strip(),
            "desarrollador": fila.find_element(By.CSS_SELECTOR, ".col-desarrollador").text.strip(),
            "anio": fila.find_element(By.CSS_SELECTOR, ".col-anio").text.strip(),
            "horas": fila.find_element(By.CSS_SELECTOR, ".col-horas").text.strip(),
        }

    def mensaje_sin_resultados(self):
        return self.texto(self.SIN_RESULTADOS)

    def mensaje_exito(self):
        return self.texto(self.MENSAJE_EXITO)

    def hay_mensaje_exito(self):
        return self.existe(self.MENSAJE_EXITO)

    # ---- acciones
    def buscar(self, texto):
        self.escribir(self.BUSCADOR, texto)
        self.clic(self.BOTON_BUSCAR)
        return self

    def ir_a_nuevo(self):
        self.clic(self.BOTON_NUEVO)
        return FormularioJuegoPage(self.driver, self.base_url)

    def editar(self, titulo):
        self._fila(titulo).find_element(By.CSS_SELECTOR, ".btn-editar").click()
        self.pausa()
        return FormularioJuegoPage(self.driver, self.base_url)

    def eliminar(self, titulo, confirmar=True):
        """Pulsa 'Eliminar' y responde al cuadro de confirmación del navegador."""
        self._fila(titulo).find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
        alerta = self.wait.until(EC.alert_is_present())
        self.pausa(1.5)  # deja ver el cuadro en el video
        if confirmar:
            alerta.accept()
        else:
            alerta.dismiss()
        self.pausa()
        return self

    def cerrar_sesion(self):
        self.clic(self.BOTON_LOGOUT)

    # ---- internos
    def _fila(self, titulo):
        self._esperar_listado()
        for fila in self.driver.find_elements(*self.FILAS):
            if fila.find_element(By.CSS_SELECTOR, ".col-titulo").text.strip() == titulo:
                return fila
        raise AssertionError(f"No se encontró el juego «{titulo}» en el listado")
