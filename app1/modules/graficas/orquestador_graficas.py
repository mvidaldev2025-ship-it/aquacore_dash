# modules/graficas/orquestador_graficas.py
from modules.graficas.procesador_graficas import ProcesadorGraficas
from modules.gestion_datos.orquestador_precio_balanceado import OrquestadorPrecioBalanceado
from modules.gestion_datos.orquestador_costo_ap import OrquestadorCostoAp
from modules.gestion_datos.orquestador_precios_camaron import OrquestadorPreciosCamaron

class OrquestadorGraficas:

    def __init__(self):
        self.procesador        = ProcesadorGraficas()
        self.orq_precio_bal    = OrquestadorPrecioBalanceado()
        self.orq_costo_ap      = OrquestadorCostoAp()
        self.orq_precios_camaron = OrquestadorPreciosCamaron()

    # ─── FILTROS ────────────────────────────────────────────────────

    def obtener_empresas(self, **kwargs):
        return self.procesador.obtener_empresas(**kwargs)

    def obtener_sectores(self, empresa: str, **kwargs):
        return self.procesador.obtener_sectores(empresa, **kwargs)

    def obtener_corridas(self, empresa: str, sector: str,
                         solo_activas: bool, **kwargs):
        return self.procesador.obtener_corridas(empresa, sector,
                                                 solo_activas, **kwargs)

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool, **kwargs):
        return self.procesador.obtener_piscinas(empresa, sector,
                                                 corrida, solo_activas, **kwargs)

    # ─── DATOS GRAFICA ──────────────────────────────────────────────

    def obtener_datos_grafica(self, empresa: str, sector: str,
                               corrida: str, piscinas: list,
                               col_eje_x: str, cols_metricas: dict,
                               **kwargs):
        return self.procesador.obtener_datos_grafica(
            empresa, sector, corrida, piscinas,
            col_eje_x, cols_metricas, **kwargs
        )

    # ─── ESTÁNDAR ───────────────────────────────────────────────────

    def obtener_estandar_vigente(self, empresa: str = None, sector: str = None, **kwargs):
        if empresa and sector:
            return self.procesador.obtener_estandar_vigente_empresa_sector(empresa, sector)
        return self.procesador.obtener_estandar_vigente(**kwargs)
    
    def obtener_estandar_vigente_empresa_sector(self, empresa: str, sector: str):
        return self.procesador.obtener_estandar_vigente_empresa_sector(empresa, sector)

    def calcular_curva_estandar(self, fn_estandar, estandar: dict,
                                 dias: list):
        return self.procesador.calcular_curva_estandar(
            fn_estandar, estandar, dias
        )

    # ─── COSTO LIBRA ESTÁNDAR ───────────────────────────────────────

    def obtener_fn_costo_libra(self, empresa: str, sector: str):
        """
        Retorna la función lambda para calcular costo libra estándar
        jalando precio balanceado y CAP de la BD
        """
        precio_bal_rec = self.orq_precio_bal.obtener_vigente()
        cap_rec        = self.orq_costo_ap.obtener_vigente_empresa_sector(
            empresa, sector
        )

        precio_bal = float(precio_bal_rec.get("precio_lb", 0)) if precio_bal_rec else 0
        cap        = float(cap_rec.get("costo_ap", 0)) if cap_rec else 0

        def fn_costo_libra(est, dias):
            if not est:
                return []
            peso_ini    = est.get("peso_inicial_gr", 0.5)
            gr_dia      = est.get("gr_dia", 0.29)
            mortalidad  = est.get("mortalidad_dia", 0.003246753)
            fca         = est.get("fca", 1.3)
            larvas_pre  = est.get("larvas_pre_m2", 14.0) * 10000
            costo_larva = est.get("costo_larva_millar", 2.3)
            costo_larva_total = (larvas_pre / 1000) * costo_larva

            resultados = []
            for d in dias:
                gr         = peso_ini + gr_dia * d
                sob        = 1 - mortalidad * d
                if sob <= 0 or gr <= 0:
                    resultados.append(None)
                    continue
                lb_camaron = larvas_pre * sob * gr / 454
                if lb_camaron <= 0:
                    resultados.append(None)
                    continue
                costo_bal  = lb_camaron * fca * precio_bal
                costo_ap_t = cap * d
                costo_total = costo_larva_total + costo_bal + costo_ap_t
                resultados.append(round(costo_total / lb_camaron, 4))
            return resultados

        return fn_costo_libra
    
    def obtener_cap_real(self, empresa: str, sector: str,
                         corrida: str, piscinas: list):
        return self.procesador.obtener_cap_real(empresa, sector, corrida, piscinas)
    
    def obtener_lb_ha_dia(self, empresa, sector, corrida, piscinas):
        return self.procesador.obtener_lb_ha_dia(empresa, sector, corrida, piscinas)
    
    def obtener_hectareas(self, empresa: str, sector: str,
                          corrida: str, piscinas: list):
        return self.procesador.obtener_hectareas(empresa, sector, corrida, piscinas)
    
    def obtener_fn_costo_total(self, empresa: str, sector: str,
                            corrida: str, piscinas: list):
        precio_bal_rec = self.orq_precio_bal.obtener_vigente()
        cap_rec        = self.orq_costo_ap.obtener_vigente_empresa_sector(
            empresa, sector
        )
        hectareas = self.obtener_hectareas(empresa, sector, corrida, piscinas)
        precio_bal = float(precio_bal_rec.get("precio_lb", 0)) if precio_bal_rec else 0
        cap        = float(cap_rec.get("costo_ap", 0)) if cap_rec else 0

        def fn_costo_total(est, dias):
            if not est:
                return []
            peso_ini           = est.get("peso_inicial_gr", 0.5)
            gr_dia             = est.get("gr_dia", 0.29)
            mortalidad         = est.get("mortalidad_dia", 0.003246753)
            fca                = est.get("fca", 1.3)
            larvas_pre_m2      = est.get("larvas_pre_m2", 14.0)
            larvas_eng_m2      = est.get("larvas_engorde_m2", 11.6)
            costo_larva_millar = est.get("costo_larva_millar", 2.3)

            larvas_pre        = larvas_pre_m2 * 10000
            larvas_eng        = larvas_eng_m2 * 10000
            costo_larva_total = (larvas_pre / 1000) * costo_larva_millar

            resultados = []
            for d in dias:
                if d == 0:
                    resultados.append(None)
                    continue
                gr  = peso_ini + gr_dia * d
                sob = 1 - mortalidad * d
                if sob <= 0 or gr <= 0:
                    resultados.append(None)
                    continue
                lb_camaron  = larvas_eng * sob * gr / 454
                costo_bal   = lb_camaron * fca * precio_bal
                costo_ap_t  = cap * d
                costo_total = (costo_larva_total + costo_bal + costo_ap_t) * hectareas
                resultados.append(round(costo_total, 2))
            return resultados

        return fn_costo_total
    
    def obtener_datos_venta(self, empresa: str, sector: str,
                            corrida: str, piscinas: list,
                            tipo: str):
        return self.procesador.obtener_datos_venta(
            empresa, sector, corrida, piscinas, tipo,
           self.orq_precios_camaron
           )
    
    def obtener_datos_venta_agrupados(self, empresa: str, sector: str,
                                   corrida: str, piscinas: list,
                                   tipo: str):
        records = self.obtener_datos_venta(empresa, sector, corrida, piscinas, tipo)
        if not records:
            return None
        datos_piscinas = {}
        for r in records:
            pisc = r["piscina"]
            if pisc not in datos_piscinas:
                datos_piscinas[pisc] = {"dias": [], "venta_total": [], "proyeccion": {}}
            datos_piscinas[pisc]["dias"].append(r["dias"])
            datos_piscinas[pisc]["venta_total"].append(r["venta_total"])
        return {
            "piscinas": datos_piscinas,
            "liquidada": False
        }

    def obtener_datos_costo_venta(self, empresa: str, sector: str,
                               corrida: str, piscinas: list, tipo: str):
        datos_costo = self.procesador.obtener_datos_grafica(
            empresa, sector, corrida, piscinas,
            col_eje_x="EDAD (EN PISCINA)",
            cols_metricas={"costo_total": "COSTO TOTAL"}
        )
        datos_venta = self.obtener_datos_venta_agrupados(
            empresa, sector, corrida, piscinas, tipo
            )
        if not datos_costo:
            return None
        if datos_venta:
            for pisc, datos in datos_venta["piscinas"].items():
                if pisc in datos_costo["piscinas"]:
                    datos_costo["piscinas"][pisc]["venta_total"] = datos["venta_total"]
                    print(f"[DEBUG] {pisc} venta_total: {datos['venta_total']}")
        return datos_costo    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    