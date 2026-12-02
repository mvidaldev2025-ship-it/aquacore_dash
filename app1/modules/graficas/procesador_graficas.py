# modules/graficas/procesador_graficas.py
from modules.graficas.etl_graficas import EtlGraficas


class ProcesadorGraficas:

    def __init__(self):
        self.etl = EtlGraficas()

    # ─── FILTROS ────────────────────────────────────────────────────

    def obtener_empresas(self, **kwargs):
        try:
            return self.etl.obtener_empresas(**kwargs)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_empresas: {e}")
            return []

    def obtener_sectores(self, empresa: str, **kwargs):
        try:
            return self.etl.obtener_sectores(empresa, **kwargs)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_sectores: {e}")
            return []

    def obtener_corridas(self, empresa: str, sector: str,
                         solo_activas: bool, **kwargs):
        try:
            return self.etl.obtener_corridas(empresa, sector,
                                              solo_activas, **kwargs)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_corridas: {e}")
            return []

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool, **kwargs):
        try:
            return self.etl.obtener_piscinas(empresa, sector,
                                              corrida, solo_activas, **kwargs)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_piscinas: {e}")
            return []

    # ─── DATOS REALES ───────────────────────────────────────────────

    def obtener_datos_grafica(self,
                               empresa: str,
                               sector: str,
                               corrida: str,
                               piscinas: list,
                               col_eje_x: str,
                               cols_metricas: dict,
                               **kwargs):
        try:
            records = self.etl.obtener_datos_grafica(
                empresa, sector, corrida, piscinas,
                col_eje_x, cols_metricas, **kwargs
            )
            if not records:
                return None

            liquidada = self.etl.es_liquidada(records, **{
                k: v for k, v in kwargs.items()
                if k in ["col_obs", "col_piscina", "vals_liquidada"]
            })

            col_piscina = kwargs.get("col_piscina", "CENTRO DE COSTO")
            es_total_lote = "Total Lote" in piscinas

            # Agrupar por piscina
            datos_por_piscina = {}
            for r in records:
                # Si es Total Lote agrupamos todo bajo una sola clave
                #if es_total_lote:
                 #   clave = "Total Lote"
                #else:
                 #    clave = r.get(col_piscina, "")
                clave = r.get(col_piscina, "")  
                if clave not in datos_por_piscina:
                    datos_por_piscina[clave] = {
                    "dias": [],
                    **{key: [] for key in cols_metricas}
                    }
                    
                dia = r.get(col_eje_x)
                if dia is not None:
                    datos_por_piscina[clave]["dias"].append(dia)
                    for key, col in cols_metricas.items():
                        val = r.get(col)
                        if val is not None:
                            datos_por_piscina[clave][key].append(val)
                            
            # Calcular lb_ha_dia si vienen ambas columnas
            for pisc, datos in datos_por_piscina.items():
                if "lb_ha_dia" in cols_metricas:
                    datos["lb_ha_dia"] = [
                        round(float(lb), 4) if lb else None
                        #round(float(lb) / float(d), 4)
                        #if d and float(d) > 0 else None
                        #for lb, d in zip(datos.get("lb_ha_dia", []),
                                        # datos.get("dias", []))
                        for lb in datos.get("lb_ha_dia", [])
                    ]
                            


            # Calcular Delta Gramos semanal
            for pisc, datos in datos_por_piscina.items():
                if "delta_gr" in cols_metricas:
                    grs = datos.get("delta_gr", [])
                    datos["delta_gr"] = [None] + [
                        round(float(grs[i]) - float(grs[i-1]), 4)
                        if grs[i] is not None and grs[i-1] is not None else None
                        for i in range(1, len(grs))
                    ]

            # Calcular proyección por piscina si liquidada
            for pisc, datos in datos_por_piscina.items():
                datos["proyeccion"] = {}
                if liquidada:
                    for key in cols_metricas:
                        dias_p, vals_p = self.etl.calcular_proyeccion(
                            datos["dias"], datos[key]
                        )
                        datos["proyeccion"][key] = {
                            "dias": dias_p,
                            "valores": vals_p
                        }

            return {
                "piscinas": datos_por_piscina,
                "liquidada": liquidada
            }

        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_datos_grafica: {e}")
            return None

    # ─── ESTÁNDAR ───────────────────────────────────────────────────

    def obtener_estandar_vigente(self, **kwargs):
        try:
            return self.etl.obtener_estandar_vigente(**kwargs)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_estandar_vigente: {e}")
            return None
        
    def obtener_estandar_vigente_empresa_sector(self, empresa: str, sector: str):
        try:
            return self.etl.obtener_estandar_vigente_empresa_sector(empresa, sector)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_estandar_vigente_empresa_sector: {e}")
            return None

    def calcular_curva_estandar(self, fn_estandar, estandar: dict,
                                 dias: list):
        try:
            return fn_estandar(estandar, dias)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error calcular_curva_estandar: {e}")
            return []
        
    def obtener_cap_real(self, empresa: str, sector: str,
                         corrida: str, piscinas: list):
        try:
            return self.etl.obtener_cap_real(empresa, sector, corrida, piscinas)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_cap_real: {e}")
            return []
        
    def obtener_lb_ha_dia(self, empresa, sector, corrida, piscinas):
        try:
            return self.etl.obtener_lb_ha_dia(empresa, sector, corrida, piscinas)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_lb_ha_dia: {e}")
            return []
        
    def obtener_hectareas(self, empresa: str, sector: str,
                          corrida: str, piscinas: list):
        try:
            return self.etl.obtener_hectareas(empresa, sector, corrida, piscinas)
        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_hectareas: {e}")
            return 1.0
    
    def obtener_datos_venta(self, empresa: str, sector: str,
                         corrida: str, piscinas: list,
                         tipo: str, orq_precios_camaron):
        try:
            records = self.etl.obtener_datos_venta(
                empresa, sector, corrida, piscinas
            )
            
            if not records:
                return []
            print(f"[DEBUG] primer record: {records[0]}")
            
            k = 0.05 if tipo == "entero" else 0.35
            precios = orq_precios_camaron.obtener_todos()

            def buscar_precio(gr_actual, tipo_buscar):

                precios_tipo = sorted(
                    [p for p in precios if p.get("tipo") == tipo_buscar],
                    key=lambda p: float(p.get("gr_min", 0))
                )
                if not precios_tipo:
                    return 0.0
                if float(gr_actual) < float(precios_tipo[0].get("gr_min", 0)):
                    return 0.0
                if float(gr_actual) > float(precios_tipo[-1].get("gr_max", 999)):
                    return float(precios_tipo[-1].get("precio_lb", 0))
                EPSILON = 0.01
                for p in precios_tipo:
                    if float(p.get("gr_min", 0)) - EPSILON <= float(gr_actual) <= float(p.get("gr_max", 999)) + EPSILON:
                        return float(p.get("precio_lb", 0))
                return 0.0


            resultados = []
            for r in records:
                dias        = r.get("EDAD (EN PISCINA)", 0)
                piscina     = r.get("CENTRO DE COSTO", "")
                gr          = float(r.get("GRAMOS PROMEDIO") or 0)
                biomasa     = float(r.get("BIOMASA PROYECTADA") or 0)
                venta_pesca = float(r.get("VENTA PESCA") or 0)
                venta_raleo = float(r.get("VENTA RALEO") or 0)
                venta_proyectada = float(r.get("VENTA PROYECTADA") or 0)

                precio_talla = buscar_precio(gr, tipo)
                print(f"[DEBUG] precios[0]: {precios[0] if precios else 'vacío'}")
                precio_neto  = precio_talla * (1 - k)
                venta_biomasa = biomasa * precio_neto
                venta_total = venta_pesca + venta_raleo + venta_biomasa + venta_proyectada

                resultados.append({
                    "piscina": piscina,
                    "dias": dias,
                    "venta_total": round(venta_total, 2)
                    })
            return resultados

        except Exception as e:
            print(f"[ProcesadorGraficas] Error obtener_datos_venta: {e}")
            return []
    
    
    
    
    
    
    
    
    
    
        
            