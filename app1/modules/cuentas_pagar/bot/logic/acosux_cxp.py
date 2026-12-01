# modules/finanzas/cuentas_pagar/bot/acosux_cxp.py
#import time
#from playwright.sync_api import Page

#TIMEOUT = 20000  # 20 segundos como en CxC

#class AcosuxCxp:

 #   def __init__(self, page: Page):
  #      self.page = page

   # def hacer_login(self, usuario: str, password: str):
    #    """Login automático en Acosux"""
     #   self.page.wait_for_selector("input[name='username']", timeout=TIMEOUT)
      #  self.page.fill("input[name='username']", usuario)
       # self.page.fill("input[name='password']", password)
        #self.page.click("button[type='submit']")
        ## Esperar que cargue CARTERA igual que en CxC
        #self.page.wait_for_selector("text=CARTERA", timeout=TIMEOUT)

    #def ir_a_cxp(self):
     #   """Cartera → Consultas → Cuentas por pagar detallado"""
      #  self.page.click("text=CARTERA")
       # self.page.click("text=Consultas")
        #self.page.click("text=Cuentas por pagar detallado")
        #self.page.wait_for_selector("select[name='empresa']", timeout=TIMEOUT)

    #def seleccionar_empresa(self, empresa: str):
     #   self.page.select_option("select[name='empresa']", label=empresa)
      #  time.sleep(1)

    #def limpiar_centro_produccion(self):
     #   """Limpia la X de centro de producción si existe"""
      #  try:
       #     x = self.page.locator(".select2-selection__clear").first
        #    if x.is_visible(timeout=3000):
         #       x.click()
          #      time.sleep(0.5)
        #except:
         #   pass

    #def escribir_fecha(self, fecha: str):
     #   """Escribe la fecha hasta"""
      #  campo = self.page.locator("input[name='hasta']").first
       # campo.fill(fecha)

    #def desmarcar_cheque(self):
     #   """Desmarca Incluir cheque si está marcado"""
      #  checkbox = self.page.locator("input[type='checkbox']").first
       # if checkbox.is_checked():
        #    checkbox.click()
         #   time.sleep(0.3)

    #def buscar(self):
     #   self.page.click("text=Buscar")

    #def esperar_resultados(self):
     #   """Igual que CxC — espera toast o datos"""
      #  time.sleep(2)
       # try:
        #    toast = self.page.locator("div#toast-container")
         #   if toast.is_visible(timeout=3000):
          #      if toast.inner_text().strip() != "":
           #         return False  # sin datos
        #except:
         #   pass
        #return True  # hay datos

    #def exportar(self):
     #   """Click exportar y retorna el download"""
      #  with self.page.expect_download(timeout=TIMEOUT) as dl:
       #     self.page.click("text=Exportar")
        #return dl.value
        
# modules/finanzas/cuentas_pagar/bot/acosux_cxp.py
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import glob
import os

TIMEOUT = 60

class AcosuxCxp:

    def __init__(self, driver):
        self.driver = driver
        self.wait   = WebDriverWait(driver, TIMEOUT)

    def hacer_login(self, usuario: str, password: str):
        time.sleep(2)
        campo = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[name='username']")
        ))
        campo.clear()
        campo.send_keys(usuario)
        self.driver.find_element(By.CSS_SELECTOR, "input[name='password']").send_keys(password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        t = 0
        while t < 30:
            if "modulos" in self.driver.current_url:
                break
            time.sleep(0.5)
            t += 0.5
        time.sleep(2)

    def ir_a_cxp(self):
        cartera = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(@href,'cartera')] | //span[normalize-space()='CARTERA']")
        ))
        cartera.click()
        consultas = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Consultas')]")
        ))
        consultas.click()
        cxp = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Cuentas por pagar (Detallado)')]")
        ))
        cxp.click()

    def seleccionar_empresa(self, empresa: str):
        time.sleep(1)
        select = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "select[name='empresa']")
        ))
        self.driver.execute_script("arguments[0].scrollIntoView(true);", select)
        time.sleep(0.5)
        Select(select).select_by_visible_text(empresa)

    def limpiar_centro_produccion(self):
        try:
            # Esperar hasta 5 segundos a que aparezca la X
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC2
            from selenium.webdriver.common.action_chains import ActionChains

            try:
                svg = WebDriverWait(self.driver, 1).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "svg.p-select-clear-icon")
                    )
                )
                ActionChains(self.driver).move_to_element(svg).click().perform()
                time.sleep(1)
                print("[DEBUG] X limpiada")
            except:
                print("[DEBUG] No hay X, centro ya vacío")

        except Exception as e:
            print(f"[DEBUG] ERROR: {e}")

    def escribir_fecha(self, fecha: str):
        campo = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[name='finFecha']")
        ))
        campo.clear()
        campo.send_keys(fecha)

    def desmarcar_cheque(self):
        try:
            cb = self.driver.find_element(By.CSS_SELECTOR, "input[name='incluirCheques']")
            if cb.is_selected():
                cb.click()
                time.sleep(0.3)
        except:
            pass

    def limpiar_footer(self):
        try:
            self.driver.execute_script("""
                let f = document.querySelector('footer span');
                if(f) f.innerText = '';
                let t = document.querySelector('div#toast-container');
                if(t) t.innerText = '';
            """)
        except:
            pass

    def obtener_footer(self):
        try:
            f = self.driver.find_element(By.CSS_SELECTOR, "footer span")
            return f.text
        except:
            return ""

    def esperar_resultados(self):
        import time
        t = 0
        while t < 30:
            btns = self.driver.find_elements(By.ID, "btnExportarDetalle")
            toast = ""
            try:
                toast = self.driver.find_element(By.CSS_SELECTOR, "div#toast-container").text
            except:
                pass
        
            exportar_visible = any(b.is_displayed() for b in btns)
        
            if exportar_visible or toast.strip() != "":
                break
            time.sleep(0.5)
            t += 0.5
    
        time.sleep(0.3)
        try:
            toast = self.driver.find_element(By.CSS_SELECTOR, "div#toast-container").text
            if toast.strip() != "":
                return False
        except:
            pass
    
        btns = self.driver.find_elements(By.ID, "btnExportarDetalle")
        return any(b.is_displayed() for b in btns)

    def click_buscar(self):
        btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(text(),'Buscar')]")
        ))
        btn.click()

    def click_exportar(self):
        btns = self.driver.find_elements(By.ID, "btnExportarDetalle")
        for btn in btns:
            if btn.is_displayed():
                btn.click()
                return

    def obtener_archivos_actuales(self, carpeta: str):
        return set(glob.glob(os.path.join(carpeta, "*.xlsx")))

    def esperar_descarga(self, carpeta: str, archivos_antes: set, timeout: int = 120):
        t = 0
        while t < timeout:
            descargando = glob.glob(os.path.join(carpeta, "*.crdownload"))
            archivos_ahora = set(glob.glob(os.path.join(carpeta, "*.xlsx")))
            nuevos = archivos_ahora - archivos_antes
            if nuevos and not descargando:
                time.sleep(0.3)
                return max(nuevos, key=os.path.getmtime)
            time.sleep(0.5)
            t += 0.5
        return None