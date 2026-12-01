# modules/compras_k/componentes/bot_kardex/logic/orquestador_bot_kardex.py
import threading
import glob
import os
from modules.compras_k.componentes.bot_kardex.logic.navegador_bot_kardex import NavegadorBotKardex, CARPETA_KARDEX
from modules.compras_k.componentes.bot_kardex.logic.acosux_kardex import AcosuxKardex
from modules.compras_k.componentes.bot_kardex.logic.renombrador_bot_kardex import (
    renombrar_descarga_kardex, crear_vacio_kardex, eliminar_vacios_kardex
)
from modules.compras_k.componentes.bot_kardex.logic.generador_fechas_kardex import generar_rangos_kardex

URL_LOGIN = "https://hengxin.acosux.com/#/login"


class OrquestadorBotKardex:

    def __init__(self, empresas, fecha_desde, fecha_hasta,
                 usuario=None, password=None, login_auto=False):
        self.empresas    = empresas
        self.fecha_desde = fecha_desde
        self.fecha_hasta = fecha_hasta
        self.usuario     = usuario
        self.password    = password
        self.login_auto  = login_auto
        self.log         = []
        self.terminado   = False
        self._thread     = None
        self.navegador   = NavegadorBotKardex()

    def registrar(self, mensaje):
        print(mensaje)
        self.log.append(mensaje)

    def ejecutar(self):
        self._thread = threading.Thread(target=self._ciclo, daemon=True)
        self._thread.start()

    def _ciclo(self):
        try:
            self.navegador.iniciar()
            self.navegador.ir_a(URL_LOGIN)

            nav = AcosuxKardex(self.navegador.driver)

            if self.login_auto and self.usuario and self.password:
                self.registrar("→ Haciendo login...")
                nav.hacer_login(self.usuario, self.password)
                self.registrar("✓ Login exitoso")
            else:
                self.registrar("⏳ Esperando login manual...")
                from selenium.webdriver.support.ui import WebDriverWait
                WebDriverWait(self.navegador.driver, 120).until(
                    lambda d: "modulos" in d.current_url
                )
                self.registrar("✓ Login detectado")

            self.registrar("→ Navegando a Kardex valorizado...")
            nav.ir_a_kardex()
            self.registrar("✓ En módulo Kardex")

            for f in glob.glob(os.path.join(CARPETA_KARDEX, "*")):
                try:
                    os.remove(f)
                except:
                    pass
            self.registrar("→ Carpeta Kardex limpiada")

            rangos = generar_rangos_kardex(self.fecha_desde, self.fecha_hasta)
            self.registrar(f"→ {len(self.empresas)} empresas × {len(rangos)} meses")

            for empresa in self.empresas:
                for fecha_desde, fecha_hasta in rangos:
                    self.registrar(f"→ {empresa} | {fecha_desde} → {fecha_hasta}")
                    nav.seleccionar_empresa(empresa)
                    nav.escribir_fechas(fecha_desde, fecha_hasta)
                    nav.limpiar_footer()
                    nav.click_buscar()
                    
                    # ← ESTO FALTABA
                    archivos_antes = nav.obtener_archivos_actuales(CARPETA_KARDEX)
                    hay_datos = nav.esperar_resultados()
                    if not hay_datos:
                        self.registrar(f"  ⚠ Sin datos: {empresa} {fecha_desde}")
                        crear_vacio_kardex(CARPETA_KARDEX, empresa, fecha_hasta)
                        continue
                    nav.click_exportar()
                    archivo = nav.esperar_descarga(CARPETA_KARDEX, archivos_antes)
                    
                    if archivo:
                        destino = renombrar_descarga_kardex(CARPETA_KARDEX, empresa, fecha_hasta, archivos_antes)
                        self.registrar(f"  ✓ Descargado: {os.path.basename(destino or archivo)}")
                    else:
                        self.registrar(f"  ✗ Timeout descarga: {empresa} {fecha_hasta}")

        except Exception as e:
            import traceback
            self.registrar(f"✗ Error: {traceback.format_exc()}")
        finally:
            self.terminado = True