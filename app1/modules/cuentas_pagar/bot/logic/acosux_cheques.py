# modules/finanzas/cuentas_pagar/bot/acosux_cheques.py
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time
import glob
import os

TIMEOUT = 60

class AcosuxCheques:

    def __init__(self, driver):
        self.driver = driver
        self.wait   = WebDriverWait(driver, TIMEOUT)

    def ir_a_cheques(self):
        bancos = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(@href,'bancos')] | //span[normalize-space()='BANCOS']")
        ))
        bancos.click()
        consultas = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Consultas')]")
        ))
        consultas.click()
        cheques = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Listado de cheques por cobrar')]")
        ))
        cheques.click()

    def seleccionar_empresa(self, empresa: str):
        time.sleep(1)
        select = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "select[name='empresa']")
        ))
        self.driver.execute_script("arguments[0].scrollIntoView(true);", select)
        time.sleep(0.5)
        Select(select).select_by_visible_text(empresa)

    def escribir_fecha(self, fecha: str):
        campo = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[name='fechaHasta']")
        ))
        campo.clear()
        campo.send_keys(fecha)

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
        btn = self.wait.until(EC.element_to_be_clickable(
            (By.ID, "btnBuscar")
        ))
        btn.click()

    def esperar_resultados(self):
        t = 0
        while t < 30:
            btns = self.driver.find_elements(By.ID, "btnExportarChequeCobrar")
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

        btns = self.driver.find_elements(By.ID, "btnExportarChequeCobrar")
        return any(b.is_displayed() for b in btns)

    def click_exportar(self):
        btns = self.driver.find_elements(By.ID, "btnExportarChequeCobrar")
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