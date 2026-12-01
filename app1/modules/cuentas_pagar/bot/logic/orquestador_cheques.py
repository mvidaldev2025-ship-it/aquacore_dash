# modules/finanzas/cuentas_pagar/bot/orquestador_cheques.py
import threading
from modules.cuentas_pagar.bot.logic.navegador_bot import NavegadorBot, CARPETA_CHEQUES
from modules.cuentas_pagar.bot.logic.acosux_cheques import AcosuxCheques
from modules.cuentas_pagar.bot.logic.renombrador_bot import renombrar_descarga, crear_vacio, eliminar_vacios
from modules.cuentas_pagar.bot.logic.generador_fechas_bot import generar_fechas

#URL_LOGIN = "https://hengxin.acosux.com/CloudWeb/#/login"
URL_LOGIN ="https://hengxin.acosux.com/#/login"

class OrquestadorCheques:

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
        self.navegador   = NavegadorBot(CARPETA_CHEQUES)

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

            nav = AcosuxCheques(self.navegador.driver)

            if self.login_auto and self.usuario and self.password:
                self.registrar("→ Haciendo login...")
                from modules.cuentas_pagar.bot.logic.acosux_cxp import AcosuxCxp
                login = AcosuxCxp(self.navegador.driver)
                login.hacer_login(self.usuario, self.password)
                self.registrar("✓ Login exitoso")
            else:
                self.registrar("⏳ Esperando login manual...")
                from selenium.webdriver.support.ui import WebDriverWait
                WebDriverWait(self.navegador.driver, 120).until(
                    lambda d: "modulos" in d.current_url
                )
                self.registrar("✓ Login detectado")

            self.registrar("→ Navegando a Cheques...")
            nav.ir_a_cheques()
            self.registrar("✓ En módulo Cheques")

            import glob, os
            for f in glob.glob(os.path.join(CARPETA_CHEQUES, "*")):
                try:
                    os.remove(f)
                except:
                    pass
            self.registrar("→ Carpeta Cheques limpiada")

            fechas = generar_fechas(self.fecha_desde, self.fecha_hasta)
            self.registrar(f"→ {len(fechas)} fechas × {len(self.empresas)} empresas")

            for empresa in self.empresas:
                for fecha in fechas:
                    self.registrar(f"→ {empresa} | {fecha}")

                    nav.seleccionar_empresa(empresa)
                    nav.escribir_fecha(fecha)
                    nav.limpiar_footer()
                    nav.click_buscar()
                    hay_datos = nav.esperar_resultados()

                    if hay_datos:
                        archivos_antes = nav.obtener_archivos_actuales(CARPETA_CHEQUES)
                        nav.click_exportar()
                        nav.esperar_descarga(CARPETA_CHEQUES, archivos_antes)
                        resultado = renombrar_descarga(CARPETA_CHEQUES, empresa, fecha, archivos_antes)
                        self.registrar(f"  ✓ {os.path.basename(resultado)}")
                    else:
                        crear_vacio(CARPETA_CHEQUES, empresa, fecha)
                        self.registrar(f"  ⚠ Sin datos")

            eliminar_vacios(CARPETA_CHEQUES)
            self.registrar("✅ Cheques completado")

        except Exception as e:
            import traceback
            self.registrar(f"✗ Error: {traceback.format_exc()}")
        finally:
            self.navegador.cerrar()
            self.terminado = True