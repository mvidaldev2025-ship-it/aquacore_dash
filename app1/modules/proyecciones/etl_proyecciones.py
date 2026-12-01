# modules/proyecciones/etl_proyecciones.py
from database.db import get_session
from database.models_tablas import parametros_proyecciones, costos_semanales
from sqlalchemy import select, distinct, func
from database.models_tablas import parametros_proyecciones, costos_semanales, factor_correccion_lb

class EtlProyecciones:

    # ─── CRUD PARAMETROS ────────────────────────────────────────────

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                parametros_proyecciones.select().order_by(
                    parametros_proyecciones.c.empresa.asc(),
                    parametros_proyecciones.c.sector.asc(),
                    parametros_proyecciones.c.parametro.asc(),
                    parametros_proyecciones.c.fecha.desc()
                )
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            r = session.execute(
                parametros_proyecciones.select()
                .where(parametros_proyecciones.c.id == id)
            ).fetchone()
            return dict(r._mapping) if r else None

    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        with get_session() as session:
            r = session.execute(
                parametros_proyecciones.select()
                .where(parametros_proyecciones.c.empresa == empresa)
                .where(parametros_proyecciones.c.sector == sector)
                .order_by(parametros_proyecciones.c.fecha.desc())
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(parametros_proyecciones.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                parametros_proyecciones.update()
                .where(parametros_proyecciones.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                parametros_proyecciones.delete()
                .where(parametros_proyecciones.c.id == id)
            )
            session.commit()

    # ─── FILTROS CASCADA ────────────────────────────────────────────

    def obtener_empresas(self):
        with get_session() as session:
            r = session.execute(
                select(distinct(costos_semanales.c["EMPRESA"]))
                .order_by(costos_semanales.c["EMPRESA"])
            ).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_sectores(self, empresa: str):
        with get_session() as session:
            r = session.execute(
                select(distinct(costos_semanales.c["CENTRO DE PRODUCCION"]))
                .where(costos_semanales.c["EMPRESA"] == empresa)
                .order_by(costos_semanales.c["CENTRO DE PRODUCCION"])
            ).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_corridas(self, empresa: str, sector: str, solo_activas: bool):
        with get_session() as session:
            vals_liquidada = ["PESCA", "LIQUIDADA"]
            if solo_activas:
                ultimo_por_piscina = (
                    select(
                        costos_semanales.c["CORRIDA"],
                        costos_semanales.c["CENTRO DE COSTO"],
                        func.max(costos_semanales.c["FECHA CORTE"]).label("ultima_fecha")
                    )
                    .where(
                        costos_semanales.c["EMPRESA"] == empresa,
                        costos_semanales.c["CENTRO DE PRODUCCION"] == sector
                    )
                    .group_by(costos_semanales.c["CORRIDA"],
                              costos_semanales.c["CENTRO DE COSTO"])
                    .subquery()
                )
                ultimo_estado = (
                    select(costos_semanales.c["CORRIDA"],
                           costos_semanales.c["OBSERVACIONES"])
                    .join(ultimo_por_piscina, (
                        costos_semanales.c["CORRIDA"] == ultimo_por_piscina.c["CORRIDA"]) & (
                        costos_semanales.c["CENTRO DE COSTO"] == ultimo_por_piscina.c["CENTRO DE COSTO"]) & (
                        costos_semanales.c["FECHA CORTE"] == ultimo_por_piscina.c["ultima_fecha"])
                    )
                    .subquery()
                )
                q = (
                    select(distinct(ultimo_estado.c["CORRIDA"]))
                    .where(
                        ~ultimo_estado.c["OBSERVACIONES"].in_(vals_liquidada) |
                        ultimo_estado.c["OBSERVACIONES"].is_(None)
                    )
                )
                r = session.execute(q.order_by(ultimo_estado.c["CORRIDA"])).fetchall()
            else:
                q = select(distinct(costos_semanales.c["CORRIDA"])).where(
                    costos_semanales.c["EMPRESA"] == empresa,
                    costos_semanales.c["CENTRO DE PRODUCCION"] == sector
                )
                r = session.execute(q.order_by(costos_semanales.c["CORRIDA"])).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool):
        with get_session() as session:
            vals_liquidada = ["PESCA", "LIQUIDADA"]
            if solo_activas:
                ultimo_por_piscina = (
                    select(
                        costos_semanales.c["CENTRO DE COSTO"],
                        func.max(costos_semanales.c["FECHA CORTE"]).label("ultima_fecha")
                    )
                    .where(
                        costos_semanales.c["EMPRESA"] == empresa,
                        costos_semanales.c["CENTRO DE PRODUCCION"] == sector,
                        costos_semanales.c["CORRIDA"] == corrida
                    )
                    .group_by(costos_semanales.c["CENTRO DE COSTO"])
                    .subquery()
                )
                ultimo_estado = (
                    select(costos_semanales.c["CENTRO DE COSTO"],
                           costos_semanales.c["OBSERVACIONES"])
                    .join(ultimo_por_piscina, (
                        costos_semanales.c["CENTRO DE COSTO"] == ultimo_por_piscina.c["CENTRO DE COSTO"]) & (
                        costos_semanales.c["FECHA CORTE"] == ultimo_por_piscina.c["ultima_fecha"])
                    )
                    .where(
                        costos_semanales.c["EMPRESA"] == empresa,
                        costos_semanales.c["CENTRO DE PRODUCCION"] == sector,
                        costos_semanales.c["CORRIDA"] == corrida
                    )
                    .subquery()
                )
                q = (
                    select(distinct(ultimo_estado.c["CENTRO DE COSTO"]))
                    .where(
                        ~ultimo_estado.c["OBSERVACIONES"].in_(vals_liquidada) |
                        ultimo_estado.c["OBSERVACIONES"].is_(None)
                    )
                )
                r = session.execute(q.order_by(ultimo_estado.c["CENTRO DE COSTO"])).fetchall()
            else:
                q = select(distinct(costos_semanales.c["CENTRO DE COSTO"])).where(
                    costos_semanales.c["EMPRESA"] == empresa,
                    costos_semanales.c["CENTRO DE PRODUCCION"] == sector,
                    costos_semanales.c["CORRIDA"] == corrida
                )
                r = session.execute(q.order_by(costos_semanales.c["CENTRO DE COSTO"])).fetchall()
            return [{"label": x[0], "value": x[0]}
                    for x in r if x[0] and x[0] != "Total Lote"]

    # ─── DATOS PISCINA ───────────────────────────────────────────────

    def obtener_datos_piscina(self, empresa: str, sector: str,
                               corrida: str, piscina: str):
        with get_session() as session:
            cols = [
                costos_semanales.c["EDAD (EN PISCINA)"],
                costos_semanales.c["GRAMOS PROMEDIO"],
                costos_semanales.c["SOBREVIVENCIA (TRANSFERIDA)"],
                costos_semanales.c["FCA"],
                costos_semanales.c["COSTO LIBRA"],
                costos_semanales.c["COSTO TOTAL"],
                costos_semanales.c["VENTA PESCA"],
                costos_semanales.c["VENTA RALEO"],
                costos_semanales.c["VENTA PROYECTADA"],
                costos_semanales.c["BIOMASA PROYECTADA"],
                costos_semanales.c["HECTAREAJE"],
                costos_semanales.c["LARVAS (ACTUALES)"],
                costos_semanales.c["LBS. PESO PLANTA"],
                costos_semanales.c["PESO INICIAL"],
                costos_semanales.c["COSTO TRANSFERENCIA"],
                costos_semanales.c["LARVA"],
                costos_semanales.c["COSTO BALANCEADO"],
                costos_semanales.c["LARVAS (TRANSFERIDAS)"],
                costos_semanales.c["SOBREVIVENCIA (LOTE)|LV COSECHA"],
            ]
            q = select(*cols).where(
                costos_semanales.c["EMPRESA"] == empresa,
                costos_semanales.c["CENTRO DE PRODUCCION"] == sector,
                costos_semanales.c["CORRIDA"] == corrida,
                costos_semanales.c["CENTRO DE COSTO"] == piscina
            ).order_by(costos_semanales.c["EDAD (EN PISCINA)"])
            r = session.execute(q).fetchall()
            return [dict(x._mapping) for x in r]

    # ─── FUNCIONES ATOMICAS ─────────────────────────────────────────

    def safe_float(self, val):
        try:
            return float(val or 0)
        except (ValueError, TypeError):
            return 0.0

    def buscar_precio(self, gr, tipo, precios):
        precios_tipo = sorted(
            [p for p in precios if p.get("tipo") == tipo],
            key=lambda p: float(p.get("gr_min", 0))
        )
        if not precios_tipo:
            return 0.0
        if float(gr) < float(precios_tipo[0].get("gr_min", 0)):
            return 0.0
        if float(gr) > float(precios_tipo[-1].get("gr_max", 999)):
            return float(precios_tipo[-1].get("precio_lb", 0))
        EPSILON = 0.01
        for p in precios_tipo:
            #if float(p.get("gr_min", 0)) <= float(gr) <= float(p.get("gr_max", 999)):
            if float(p.get("gr_min", 0)) - EPSILON <= float(gr) <= float(p.get("gr_max", 999)) + EPSILON:
                return float(p.get("precio_lb", 0))
        return 0.0

    def calcular_fila_real(self, r: dict, tipo: str, precios: list,
                        factor: float = 0.05, es_ultimo: bool = False,
                        gr_dia_override=None, mortalidad_override=None) -> dict:
        k           = 0.05 if tipo == "entero" else 0.35
        dias        = int(self.safe_float(r.get("EDAD (EN PISCINA)")))
        gr          = self.safe_float(r.get("GRAMOS PROMEDIO"))
        costo_total = self.safe_float(r.get("COSTO TOTAL"))
        lb_planta   = self.safe_float(r.get("LBS. PESO PLANTA"))
        larvas_act = int(self.safe_float(r.get("LARVAS (ACTUALES)")))
        peso_inicial = self.safe_float(r.get("PESO INICIAL"))
        venta_pesca = self.safe_float(r.get("VENTA PESCA"))
        venta_raleo = self.safe_float(r.get("VENTA RALEO"))
        venta_proy  = self.safe_float(r.get("VENTA PROYECTADA"))
        costo_transf  = self.safe_float(r.get("COSTO TRANSFERENCIA"))
        costo_larva_r = self.safe_float(r.get("LARVA"))
        costo_bal_r   = self.safe_float(r.get("COSTO BALANCEADO"))
        hectareas     = self.safe_float(r.get("HECTAREAJE"))
        
        costo_ap_dia = round(
            (costo_total - costo_bal_r - costo_larva_r - costo_transf) / 
            (hectareas * dias), 4
        ) if hectareas > 0 and dias > 0 else 0.0

        # Solo el ultimo punto se recalcula con overrides
        if es_ultimo:
            if gr_dia_override is not None:
                gr = peso_inicial + gr_dia_override * dias
            if mortalidad_override is not None:
                larvas_iniciales = larvas_act / max(self.safe_float(
                    r.get("SOBREVIVENCIA (TRANSFERIDA)")), 0.001)
                larvas_act = larvas_iniciales * (1 - mortalidad_override / 100 * dias)

        biomasa_proy = larvas_act * gr * (1 - factor) / 454
        lb_total     = lb_planta + biomasa_proy

        precio_base  = self.buscar_precio(gr, tipo, precios)
        precio_neto  = precio_base * (1 - k)
        venta_bio    = precio_neto * biomasa_proy
        venta_total  =max(0, venta_pesca + venta_raleo + venta_proy + venta_bio)

        costo_libra  = round(costo_total / lb_total, 4) if lb_total > 0 else 0.0
        precio_libra = round(venta_total / lb_total, 4) if lb_total > 0 else 0.0

        margen       = round((venta_total - costo_total) / costo_total * 100, 2) \
            if costo_total > 0 else None
        margen_anual = round(margen * 365 / dias, 2) \
            if margen and dias > 0 else None

        return {
            "dia":          dias,
            "gr":           round(gr, 2),
            "lb":           round(lb_total, 2),
            "costo_libra":  costo_libra,
            "precio_libra": precio_libra,
            "costo_total":  round(costo_total, 2),
            "venta_total":  round(venta_total, 2),
            "margen":       margen,
            "margen_anual": margen_anual,
            "proyectado":   False,
            "lb_planta":    round(lb_planta, 2),
            "larvas_act": larvas_act,
            "sob": round(self.safe_float(r.get("SOBREVIVENCIA (TRANSFERIDA)")), 4),
            "costo_ap_dia": costo_ap_dia,
            "hectareas":    round(hectareas, 2),    
            "fca":          round(self.safe_float(r.get("FCA")), 2), 
            }

    
    def obtener_factor_correccion(self, empresa: str, sector: str) -> float:
        with get_session() as session:
            r = session.execute(
                factor_correccion_lb.select()
                .where(factor_correccion_lb.c.empresa == empresa)
                .where(factor_correccion_lb.c.sector == sector)
                .order_by(factor_correccion_lb.c.fecha.desc())
                .limit(1)
            ).fetchone()
            return float(r._mapping["factor"]) if r else 0.05
    
    def calcular_gr_dia(self, gr_promedio: float, peso_inicial: float, dias: int) -> float:
        if dias <= 0:
            return 0.0
        return round((gr_promedio - peso_inicial) / dias, 4)

    def calcular_mortalidad_pct(self, sobrevivencia: float, dias: int) -> float:
        if dias <= 0:
            return 0.0
        return round((1 - sobrevivencia) / dias * 100, 4)
    