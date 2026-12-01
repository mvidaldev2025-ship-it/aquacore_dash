# modules/compras_k/componentes/bot_kardex/logic/navegador_bot_kardex.py
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

CARPETA_KARDEX = r"C:\Galveira_Downloads\compras\kardex"
#URL_LOGIN      = "https://hengxin.acosux.com/CloudWeb/#/login"
URL_LOGIN="https://hengxin.acosux.com/#/login"


class NavegadorBotKardex:

    def __init__(self):
        self.carpeta_descargas = CARPETA_KARDEX
        self.driver = None

    def iniciar(self):
        os.makedirs(CARPETA_KARDEX, exist_ok=True)

        opciones = Options()
        prefs = {
            "download.default_directory": self.carpeta_descargas,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
        }
        opciones.add_experimental_option("prefs", prefs)
        opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
        opciones.add_argument("--start-maximized")

        servicio = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=servicio, options=opciones)

    def cerrar(self):
        try:
            if self.driver:
                self.driver.quit()
        except:
            pass
        finally:
            self.driver = None

    def ir_a(self, url: str):
        self.driver.get(url)