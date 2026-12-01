# modules/compras_k/componentes/bot_kardex/logic/acosux_kardex.py
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time
import glob
import os

TIMEOUT = 60

# ============================================================
# IDs y selectores — ajustar según Acosux Kardex valorizado
# ============================================================
SELECTOR_EMPRESA      = "select[name='empresaSeleccionada']"
SELECTOR_FECHA_DESDE  = "input[name='fechaDesde']"
SELECTOR_FECHA_HASTA  = "input[name='fechaHasta']"
BTN_BUSCAR_XPATH = "//button[@id='btnBuscarKardex']"
BTN_EXPORTAR_ID = "btnExportarKardex"       # ← verificar en F12
TOAST_CONTAINER       = "div#toast-container"
MODULO_INVENTARIO     = "//span[normalize-space()='INVENTARIO']"
MENU_CONSULTAS        = "//a[contains(text(),'Consultas')]"
MENU_KARDEX           = "//a[contains(text(),'Kardex valorizado')]"
# ============================================================


class AcosuxKardex:

    def __init__(self, driver):
        self.driver = driver
        self.wait   = WebDriverWait(driver, TIMEOUT)

    def hacer_login(self, usuario: str, password: str):
        self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[name='username']")
        )).send_keys(usuario)
        self.driver.find_element(
            By.CSS_SELECTOR, "input[name='password']"
        ).send_keys(password)
        self.driver.find_element(
            By.CSS_SELECTOR, "button[type='submit']"
        ).click()
        self.wait.until(EC.presence_of_element_located(
            (By.XPATH, MODULO_INVENTARIO)
        ))

    def ir_a_kardex(self):
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, MODULO_INVENTARIO)
        )).click()
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, MENU_CONSULTAS)
        )).click()
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, MENU_KARDEX)
        )).click()

    def seleccionar_empresa(self, empresa: str):
        time.sleep(1)
        select = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, SELECTOR_EMPRESA)
        ))
        self.driver.execute_script("arguments[0].scrollIntoView(true);", select)
        time.sleep(0.5)
        Select(select).select_by_visible_text(empresa)

    def escribir_fechas(self, fecha_desde: str, fecha_hasta: str):
        from selenium.webdriver.common.keys import Keys

        campo_desde = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[name='fechaDesde']")
        ))
        campo_desde.clear()
        campo_desde.send_keys(fecha_desde)
        campo_desde.send_keys(Keys.TAB)

        campo_hasta = self.driver.find_element(
            By.CSS_SELECTOR, "input[name='fechaHasta']"
        )
        campo_hasta.clear()
        campo_hasta.send_keys(fecha_hasta)
        campo_hasta.send_keys(Keys.TAB)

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

    def click_buscar(self):
        # esperar que desaparezca el overlay de carga
        self.wait.until(EC.invisibility_of_element_located(
           (By.CSS_SELECTOR, "div.pantalla-completa.opaco")
        ))
        btn = self.wait.until(EC.element_to_be_clickable(
            (By.ID, "btnBuscarKardex")
        ))
        btn.click()

    def esperar_resultados(self):
        t = 0
        while t < 60:
            btns = self.driver.find_elements(By.ID, "btnExportarKardex")
            toast = ""
            try:
                toast = self.driver.find_element(
                    By.CSS_SELECTOR, "div#toast-container"
                ).text
            except:
                pass
            exportar_visible = any(b.is_displayed() for b in btns)
            if exportar_visible or toast.strip() != "":
                break
            time.sleep(0.5)
            t += 0.5

        time.sleep(0.3)
        try:
            toast = self.driver.find_element(
                By.CSS_SELECTOR, "div#toast-container"
            ).text
            if toast.strip() != "":
                return False
        except:
            pass

        btns = self.driver.find_elements(By.ID, "btnExportarKardex")
        return any(b.is_displayed() for b in btns)


    def click_exportar(self):
        btns = self.driver.find_elements(By.ID, BTN_EXPORTAR_ID)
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