# modules/proyecciones/orquestador_proyecciones.py
from modules.proyecciones.procesador_proyecciones import ProcesadorProyecciones
from modules.gestion_datos.orquestador_precios_camaron import OrquestadorPreciosCamaron
from modules.gestion_datos.orquestador_costo_ap import OrquestadorCostoAp
from modules.gestion_datos.orquestador_precio_balanceado import OrquestadorPrecioBalanceado
from modules.gestion_datos.orquestador_estandares_curva import OrquestadorEstandardesCurva

class OrquestadorProyecciones:

    def __init__(self):
        self.procesador          = ProcesadorProyecciones()
        self.orq_precios_camaron = OrquestadorPreciosCamaron()
        self.orq_costo_ap        = OrquestadorCostoAp()
        self.orq_precio_bal      = OrquestadorPrecioBalanceado()
        self.orq_estandar_curva  = OrquestadorEstandardesCurva()

    # ─── FILTROS ────────────────────────────────────────────────────

    def obtener_empresas(self):
        return self.procesador.obtener_empresas()

    def obtener_sectores(self, empresa: str):
        return self.procesador.obtener_sectores(empresa)

    def obtener_corridas(self, empresa: str, sector: str, solo_activas: bool):
        return self.procesador.obtener_corridas(empresa, sector, solo_activas)

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool):
        return self.procesador.obtener_piscinas(empresa, sector,
                                                 corrida, solo_activas)

    # ─── DATOS REALES ───────────────────────────────────────────────

    def obtener_datos_reales(self, empresa, sector, corrida, piscina,
                          tipo, gr_dia_override=None, mortalidad_override=None):
        precios = self.orq_precios_camaron.obtener_todos()
        return self.procesador.obtener_datos_reales(
            empresa, sector, corrida, piscina, tipo, precios,
            gr_dia_override=gr_dia_override,
            mortalidad_override=mortalidad_override
        )
    
    def estimar_parametros(self, records: list) -> dict:
        return self.procesador.estimar_parametros(records)
    
    def calcular_proyeccion(self, empresa: str, sector: str,
                             corrida: str, piscina: str,
                             dias_proyectar: list, tipo: str,
                             gr_dia_override: float = None,
                             mortalidad_override: float = None,
                             eco=None) -> list:
        print(f"[DEBUG ORQ] calcular_proyeccion dias={dias_proyectar}")
        proveedor = (eco or {}).get("proveedor")
        records_bal = self.orq_precio_bal.obtener_tabla()
        rec = next((r for r in records_bal if r.get("proveedor") == proveedor), None)
        precio_bal = float(rec.get("precio_lb", 0)) if rec else 0.0
        
        try:
            records = self.procesador.etl.obtener_datos_piscina(
                empresa, sector, corrida, piscina
            )
            if not records:
                return []
            
            precios        = self.orq_precios_camaron.obtener_todos()
            factor         = self.procesador.etl.obtener_factor_correccion(empresa, sector)
            params_estandar = self.procesador.obtener_vigente_empresa_sector(empresa, sector) \
                if hasattr(self.procesador, 'obtener_vigente_empresa_sector') else []
            
            if not params_estandar:
                estandar_curva = self.orq_estandar_curva.obtener_vigente_empresa_sector(
                    empresa, sector
                ) or {}
                params_estandar = [
                    {
                        "parametro": "gr_dia",
                        "mu": estandar_curva.get("gr_dia", 0.29),
                        "sigma": 0,
                        "distribucion": "normal"
                    },
                    {
                        "parametro": "mortalidad",
                        "mu": estandar_curva.get("mortalidad_dia", 0.003246) * 100,
                        "sigma": 0,
                        "distribucion": "normal"
                    }
                 ]
                   
             # Ultimo real calculado
            reales  = self.obtener_datos_reales(empresa, sector, corrida, piscina, tipo)
            if not reales:
                return []
            ultimo_real = reales[-1]
            # Agregar datos extra que necesita el modelo
            ultimo_r    = records[-1]
            ultimo_real["EDAD (EN PISCINA)"] = ultimo_real.get("dia")
            ultimo_real["larvas_act"]        = self.procesador.etl.safe_float(
                ultimo_r.get("LARVAS (ACTUALES)"))
            ultimo_real["hectareas"]         = self.procesador.etl.safe_float(
                ultimo_r.get("HECTAREAJE"))
            ultimo_real["venta_pesca"]       = self.procesador.etl.safe_float(
                ultimo_r.get("VENTA PESCA"))
            ultimo_real["venta_raleo"]       = self.procesador.etl.safe_float(
                ultimo_r.get("VENTA RALEO"))
            ultimo_real["venta_proyectada"]  = self.procesador.etl.safe_float(
                ultimo_r.get("VENTA PROYECTADA"))
            ultimo_real["larvas_transferidas"] = self.procesador.etl.safe_float(
                ultimo_r.get("LARVAS (TRANSFERIDAS)"))
            ultimo_real["larvas_cosechadas"]   = self.procesador.etl.safe_float(
                ultimo_r.get("SOBREVIVENCIA (LOTE)|LV COSECHA"))
            
            
            print(f"[DEBUG ORQ2] llamando procesador con ultimo_real={ultimo_real}")
            estandar_curva = self.orq_estandar_curva.obtener_vigente_empresa_sector(
                empresa, sector
            ) or {}
            
            return self.procesador.calcular_proyeccion(
                records=records,
                ultimo_real=ultimo_real,
                dias_proyectar=dias_proyectar,
                params_estandar=params_estandar,
                precio_bal=precio_bal,
                factor=factor,
                tipo=tipo,
                precios=precios,
                gr_dia_override=gr_dia_override,
                mortalidad_override=mortalidad_override,
                estandar_curva=estandar_curva
            )
        except Exception as e:
            print(f"[OrquestadorProyecciones] Error calcular_proyeccion: {e}")
            return []
    
    def obtener_estadisticos(self, empresa: str, sector: str,
                         corrida: str, piscina: str) -> dict:
        try:
            records = self.procesador.etl.obtener_datos_piscina(
                empresa, sector, corrida, piscina
            )
            if not records:
                return {}
            params_estandar = self.procesador.obtener_vigente_empresa_sector(
                empresa, sector
            )
            estandar_curva = self.orq_estandar_curva.obtener_vigente_empresa_sector(
                empresa, sector
            ) or {}
            if not params_estandar:
                params_estandar = [
                    {
                        "parametro": "gr_dia",
                        "mu": estandar_curva.get("gr_dia", 0.29),
                        "sigma": 0,
                        "distribucion": "normal"
                    },
                    {
                        "parametro": "mortalidad",
                        "mu": estandar_curva.get("mortalidad_dia", 0.003246) * 100,
                        "sigma": 0,
                        "distribucion": "normal"
                    }
                ]
            return self.procesador.estimar_parametros_proyeccion(
                records, params_estandar, estandar_curva=estandar_curva
            )
        except Exception as e:
            print(f"[OrquestadorProyecciones] Error obtener_estadisticos: {e}")
            return {}
    
    def obtener_precio_bal(self, proveedor: str) -> float:
        records_bal = self.orq_precio_bal.obtener_tabla()
        rec = next((r for r in records_bal if r.get("proveedor") == proveedor), None)
        return float(rec.get("precio_lb", 0.45)) if rec else 0.45
    
    
    
    
    
    
    
    
    