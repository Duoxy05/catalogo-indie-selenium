"""Clase base de todos los Page Objects: esperas explícitas y acciones comunes."""
import os
import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Pausa (en segundos) entre acciones. Útil para que se vea bien en el video:
#   Windows (PowerShell):  $env:DEMO_DELAY="0.7"
#   Linux/Mac:             DEMO_DELAY=0.7 pytest
DEMO_DELAY = float(os.getenv("DEMO_DELAY", "0"))


class BasePage:
    TIMEOUT = 8

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, self.TIMEOUT)

    # ---- navegación
    def abrir(self, ruta):
        self.driver.get(self.base_url + ruta)
        self.pausa()

    @property
    def url_actual(self):
        return self.driver.current_url

    # ---- acciones
    def escribir(self, locator, texto):
        elemento = self.wait.until(EC.visibility_of_element_located(locator))
        elemento.clear()
        if texto not in (None, ""):
            elemento.send_keys(str(texto))
        self.pausa(0.5)

    def clic(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()
        self.pausa()

    # ---- lecturas
    def texto(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).text.strip()

    def valor(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).get_attribute("value")

    def existe(self, locator, timeout=2):
        try:
            WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def pausa(self, factor=1.0):
        if DEMO_DELAY:
            time.sleep(DEMO_DELAY * factor)
