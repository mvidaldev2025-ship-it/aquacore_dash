# modules/proyecciones/procesador_proyecciones.py
from modules.proyecciones.etl_proyecciones import EtlProyecciones
from modules.proyecciones.modelos_proyecciones import ModelosProyecciones

class ProcesadorProyecciones:

    def __init__(self):
        self.etl = EtlProyecciones()
        self.modelos = ModelosProyecciones()

    # ─── FILTROS ────────────────────────────────────────────────────

    def obtener_empresas(self):
        try:
            return self.etl.obtener_empresas()
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_empresas: {e}")
            return []

    def obtener_sectores(self, empresa: str):
        try:
            return self.etl.obtener_sectores(empresa)
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_sectores: {e}")
            return []

    def obtener_corridas(self, empresa: str, sector: str, solo_activas: bool):
        try:
            return self.etl.obtener_corridas(empresa, sector, solo_activas)
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_corridas: {e}")
            return []

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool):
        try:
            return self.etl.obtener_piscinas(empresa, sector, corrida, solo_activas)
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_piscinas: {e}")
            return []

    # ─── DATOS REALES ───────────────────────────────────────────────

    def obtener_datos_reales(self, empresa, sector, corrida, piscina,
                          tipo, precios, gr_dia_override=None,
                          mortalidad_override=None):
        try:
            records = self.etl.obtener_datos_piscina(empresa, sector, corrida, piscina)
            if not records:
                return []
            factor = self.etl.obtener_factor_correccion(empresa, sector)
            resultado = []
            for i, r in enumerate(records):
                es_ultimo = (i == len(records) - 1)
                resultado.append(
                    self.etl.calcular_fila_real(
                        r, tipo, precios, factor,
                        es_ultimo=es_ultimo,
                        gr_dia_override=gr_dia_override if es_ultimo else None,
                        mortalidad_override=mortalidad_override if es_ultimo else None
                        )
                    )
            return resultado
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_datos_reales: {e}")
            return []
        
        
        
    def estimar_parametros(self, records: list) -> dict:
        try:
            ultimo = records[-1]
            gr     = self.etl.safe_float(ultimo.get("GRAMOS PROMEDIO"))
            peso_i = self.etl.safe_float(ultimo.get("PESO INICIAL"))
            dias   = int(self.etl.safe_float(ultimo.get("EDAD (EN PISCINA)")))
            sob    = self.etl.safe_float(ultimo.get("SOBREVIVENCIA (TRANSFERIDA)"))

            return {
                "gr_dia":     self.etl.calcular_gr_dia(gr, peso_i, dias),
                "mortalidad": self.etl.calcular_mortalidad_pct(sob, dias)
            }
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error estimar_parametros: {e}")
            return {"gr_dia": 0.29, "mortalidad": 0.32}  
        
    def estimar_parametros_proyeccion(self, records: list,
                                      params_estandar: list,
                                      estandar_curva: dict = None) -> dict:
        try:
            std_dict = {p.get("parametro"): p for p in (params_estandar or [])}
        
            est_gr   = self.modelos.estimar_gr_dia(records)
            est_mort = self.modelos.estimar_mortalidad(records)
            gr_sel   = self.modelos.seleccionar_gr_dia(
                est_gr, std_dict.get("gr_dia")
            )
            mort_sel = self.modelos.seleccionar_mortalidad(
                est_mort, std_dict.get("mortalidad"),
                estandar_curva=estandar_curva
            )
            ultimo = records[-1]
            hectareas    = self.etl.safe_float(ultimo.get("HECTAREAJE"))
            dias         = int(self.etl.safe_float(ultimo.get("EDAD (EN PISCINA)")))
            costo_total  = self.etl.safe_float(ultimo.get("COSTO TOTAL"))
            costo_bal    = self.etl.safe_float(ultimo.get("COSTO BALANCEADO"))
            costo_larva  = self.etl.safe_float(ultimo.get("LARVA"))
            costo_transf = self.etl.safe_float(ultimo.get("COSTO TRANSFERENCIA"))
            cap_estimado = round(
                (costo_total - costo_bal - costo_larva - costo_transf) /
                (hectareas * dias), 4
                ) if hectareas > 0 and dias > 0 else 0.0

            cap_sel = self.modelos.seleccionar_cap(
                cap_estimado, std_dict.get("costo_ap")
                )
        
            return {
                "gr_dia":     gr_sel,
                "mortalidad": mort_sel,
                "cap":        cap_sel,
                "est_gr":     est_gr,
                "est_mort":   est_mort
            }
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error estimar_parametros_proyeccion: {e}")
            return {}

        
    def calcular_proyeccion(self, records: list, ultimo_real: dict,
                             dias_proyectar: list, params_estandar: list,
                             precio_bal: float, 
                             factor: float, tipo: str, precios: list,
                             gr_dia_override: float = None,
                             mortalidad_override: float = None,
                             estandar_curva: dict = None) -> list:
        print(f"[DEBUG PROC] records={len(records)} dias={dias_proyectar} ultimo={ultimo_real}")
        try:
            estimados = self.estimar_parametros_proyeccion(records, params_estandar,
                                                           estandar_curva=estandar_curva)
            
            gr_dia     = gr_dia_override if gr_dia_override is not None \
               else estimados.get("gr_dia", {}).get("valor")
            mortalidad = mortalidad_override if mortalidad_override is not None \
                else estimados.get("mortalidad", {}).get("valor")
            cap = estimados.get("cap", {}).get("valor") 
                
            resultado = []
            for dia in dias_proyectar:
                punto = self.modelos.proyectar_punto(
                    ultimo=ultimo_real,
                    dias_futuro=dia,
                    gr_dia=gr_dia,
                    mortalidad_pct=mortalidad,
                    precio_bal=precio_bal,
                    cap=cap,
                    factor=factor,
                    tipo=tipo,
                    precios=precios,
                    etl=self.etl
                )
                if punto:
                    resultado.append(punto)
            return resultado
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error calcular_proyeccion: {e}")
            return []
        
    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        try:
            return self.etl.obtener_vigente_empresa_sector(empresa, sector)
        except Exception as e:
            print(f"[ProcesadorProyecciones] Error obtener_vigente_empresa_sector: {e}")
            return []
        
    
    
    
    
    
    