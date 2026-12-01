# modules/finanzas/cuentas_pagar/bot/navegador_bot.py
#import os
#from playwright.sync_api import sync_playwright

#CARPETA_TEMP    = r"C:\Galveira_Downloads\temp"
#CARPETA_CXP     = r"C:\Galveira_Downloads\finanzas\cxp"
#CARPETA_CHEQUES = r"C:\Galveira_Downloads\finanzas\cheques"
#URL_LOGIN       = "https://hengxin.acosux.com/CloudWeb/#/modulos"

#class NavegadorBot:

 #   def __init__(self):
  #      self._playwright = None
   #     self.browser     = None
    #    self.context     = None
     #   self.page        = None

    #def iniciar(self):
     #   for carpeta in [CARPETA_TEMP, CARPETA_CXP, CARPETA_CHEQUES]:
      #      os.makedirs(carpeta, exist_ok=True)

       # self._playwright = sync_playwright().start()
        #self.browser = self._playwright.chromium.launch(
         #   headless=False,
          #  downloads_path=CARPETA_TEMP
        #)
        #self.context = self.browser.new_context(accept_downloads=True)
        #self.page = self.context.new_page()
        #self.page.goto(URL_LOGIN)

    #def cerrar(self):
     #   if self.browser:
      #      self.browser.close()
       # if self._playwright:
        #    self._playwright.stop()
        
# modules/finanzas/cuentas_pagar/bot/navegador_bot.py
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

CARPETA_TEMP    = r"C:\Galveira_Downloads\temp"
CARPETA_CXP     = r"C:\Galveira_Downloads\finanzas\cxp"
CARPETA_CHEQUES = r"C:\Galveira_Downloads\finanzas\cheques"

class NavegadorBot:

    def __init__(self, carpeta_descargas: str):
        self.carpeta_descargas = carpeta_descargas
        self.driver = None

    def iniciar(self):
        for carpeta in [CARPETA_TEMP, CARPETA_CXP, CARPETA_CHEQUES]:
            os.makedirs(carpeta, exist_ok=True)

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