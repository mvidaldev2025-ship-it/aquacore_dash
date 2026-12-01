# modules/finanzas/cuentas_pagar/bot/orquestador_bot.py
#import threading
#import subprocess
#import json
#import sys
#import os


#class OrquestadorBot:

 #   def __init__(self, empresas, fecha_desde, fecha_hasta,
  #               usuario=None, password=None, login_auto=False):
   #     self.empresas    = empresas
    #    self.fecha_desde = fecha_desde
     #   self.fecha_hasta = fecha_hasta
      #  self.usuario     = usuario
       # self.password    = password
        #self.login_auto  = login_auto
        #self.log         = []
        #self._thread     = None

    #def registrar(self, mensaje):
        #print(mensaje)
        #self.log.append(mensaje)

    #def ejecutar(self):
        #self._thread = threading.Thread(target=self._ciclo, daemon=True)
        #self._thread.start()

    #def _ciclo(self):
        #config = {
          #  "empresas":    self.empresas,
          #  "fecha_desde": self.fecha_desde,
         #   "fecha_hasta": self.fecha_hasta,
          #  "usuario":     self.usuario,
          #  "password":    self.password,
          #  "login_auto":  self.login_auto
        #}

        #runner = os.path.join(
          #  os.path.dirname(__file__), "runner_bot.py"
       # )

       # proceso = subprocess.Popen(
           # [sys.executable, runner, json.dumps(config)],
           # stdout=subprocess.PIPE,
            #stderr=subprocess.STDOUT,
            #text=True,
            #encoding="utf-8"
        #)

        #for linea in proceso.stdout:
         #   self.registrar(linea.strip())

        #proceso.wait()
        
# modules/finanzas/cuentas_pagar/bot/orquestador_bot.py
import threading
from modules.cuentas_pagar.bot.logic.navegador_bot import NavegadorBot, CARPETA_CXP
from modules.cuentas_pagar.bot.logic.acosux_cxp import AcosuxCxp
from modules.cuentas_pagar.bot.logic.renombrador_bot import renombrar_descarga, crear_vacio, eliminar_vacios
from modules.cuentas_pagar.bot.logic.generador_fechas_bot import generar_fechas



#URL_LOGIN = "https://hengxin.acosux.com/CloudWeb/#/login"
URL_LOGIN ="https://hengxin.acosux.com/#/login"

class OrquestadorBot:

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
        self.navegador   = NavegadorBot(CARPETA_CXP)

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

            nav = AcosuxCxp(self.navegador.driver)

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

            self.registrar("→ Navegando a CxP...")
            nav.ir_a_cxp()
            self.registrar("✓ En módulo CxP")

            # Limpiar carpeta
            import glob, os
            for f in glob.glob(os.path.join(CARPETA_CXP, "*")):
                try:
                    os.remove(f)
                except:
                    pass
            self.registrar("→ Carpeta CxP limpiada")

            fechas = generar_fechas(self.fecha_desde, self.fecha_hasta)
            self.registrar(f"→ {len(fechas)} fechas × {len(self.empresas)} empresas")

            primera = True

            for empresa in self.empresas:
                for fecha in fechas:
                    self.registrar(f"→ {empresa} | {fecha}")

                    nav.seleccionar_empresa(empresa)
                    nav.limpiar_centro_produccion()
                    nav.escribir_fecha(fecha)

                    if primera:
                        nav.desmarcar_cheque()
                        primera = False

                    nav.limpiar_footer()
                    nav.click_buscar()
                    hay_datos = nav.esperar_resultados()

                    if hay_datos:
                        archivos_antes = nav.obtener_archivos_actuales(CARPETA_CXP)
                        nav.click_exportar()
                        nav.esperar_descarga(CARPETA_CXP, archivos_antes)
                        resultado = renombrar_descarga(CARPETA_CXP, empresa, fecha, archivos_antes)
                        self.registrar(f"  ✓ {os.path.basename(resultado)}")
                    else:
                        crear_vacio(CARPETA_CXP, empresa, fecha)
                        self.registrar(f"  ⚠ Sin datos")

            eliminar_vacios(CARPETA_CXP)
            self.registrar("✅ CxP completado")

        except Exception as e:
            import traceback
            self.registrar(f"✗ Error: {traceback.format_exc()}")
        finally:
            self.navegador.cerrar()
            self.terminado = True 