# modules/graficas/etl_graficas.py
import numpy as np
from sqlalchemy import select, distinct
from database.db import get_session
from database.models_tablas import costos_semanales, estandares_curva


class EtlGraficas:

    # ─── FILTROS ────────────────────────────────────────────────────

    def obtener_empresas(self, tabla=None, col_empresa="EMPRESA"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            r = session.execute(
                select(distinct(tabla.c[col_empresa]))
                .order_by(tabla.c[col_empresa])
            ).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_sectores(self, empresa: str, tabla=None,
                         col_empresa="EMPRESA",
                         col_sector="CENTRO DE PRODUCCION"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            r = session.execute(
                select(distinct(tabla.c[col_sector]))
                .where(tabla.c[col_empresa] == empresa)
                .order_by(tabla.c[col_sector])
            ).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_corridas(self, empresa: str, sector: str,
                         solo_activas: bool, tabla=None,
                         col_empresa="EMPRESA",
                         col_sector="CENTRO DE PRODUCCION",
                         col_corrida="CORRIDA",
                         col_piscina="CENTRO DE COSTO",
                         col_obs="OBSERVACIONES",
                         col_fecha="FECHA CORTE",
                         vals_liquidada=None):
        
        tabla = tabla or costos_semanales
        vals_liquidada = vals_liquidada or ["PESCA", "LIQUIDADA"]
        with get_session() as session:
            if solo_activas:
                from sqlalchemy import func
                ultimo_por_piscina = (
                    select(
                        tabla.c[col_corrida],
                        tabla.c[col_piscina],
                        func.max(tabla.c[col_fecha]).label("ultima_fecha")
                    )
                    .where(
                        tabla.c[col_empresa] == empresa,
                        tabla.c[col_sector] == sector
                    )
                    .group_by(tabla.c[col_corrida], tabla.c[col_piscina])
                    .subquery()
                )
                # Unir con tabla original para ver el estado del ultimo registro
                ultimo_estado = (
                    select(tabla.c[col_corrida], tabla.c[col_obs])
                    .join(ultimo_por_piscina, (
                        tabla.c[col_corrida] == ultimo_por_piscina.c[col_corrida]) & (
                            tabla.c[col_piscina] == ultimo_por_piscina.c[col_piscina]) & (
                                tabla.c[col_fecha] == ultimo_por_piscina.c["ultima_fecha"])
                                )
                
                    .subquery()
                )
                    # Corridas que tienen al menos una piscina activa en su ultimo registro
                activas = (
                        select(distinct(ultimo_estado.c[col_corrida]))
                        .where(
                            ~ultimo_estado.c[col_obs].in_(vals_liquidada) |
                            ultimo_estado.c[col_obs].is_(None)
                        )
                    )
                r = session.execute(activas.order_by(ultimo_estado.c[col_corrida])).fetchall()
            else:
                q = select(distinct(tabla.c[col_corrida])).where(
                        tabla.c[col_empresa] == empresa,
                        tabla.c[col_sector] == sector
                )
                r = session.execute(q.order_by(tabla.c[col_corrida])).fetchall()
            return [{"label": x[0], "value": x[0]} for x in r if x[0]]

    def obtener_piscinas(self, empresa: str, sector: str,
                         corrida: str, solo_activas: bool,
                         tabla=None,
                         col_empresa="EMPRESA",
                         col_sector="CENTRO DE PRODUCCION",
                         col_corrida="CORRIDA",
                         col_piscina="CENTRO DE COSTO",
                         col_obs="OBSERVACIONES",
                         col_fecha="FECHA CORTE",
                         vals_liquidada=None):
        tabla = tabla or costos_semanales
        vals_liquidada = vals_liquidada or ["PESCA", "LIQUIDADA"]
        with get_session() as session:
            if solo_activas:
                from sqlalchemy import func
                # Ultimo registro por piscina
                ultimo_por_piscina = (
                    select(
                        tabla.c[col_piscina],
                        func.max(tabla.c[col_fecha]).label("ultima_fecha")
                    )
                    .where(
                        tabla.c[col_empresa] == empresa,
                        tabla.c[col_sector] == sector,
                        tabla.c[col_corrida] == corrida
                    )
                    .group_by(tabla.c[col_piscina])
                    .subquery()
                )
                # Estado del ultimo registro por piscina
                ultimo_estado = (
                    select(tabla.c[col_piscina], tabla.c[col_obs])
                    .join(ultimo_por_piscina, (
                        tabla.c[col_piscina] == ultimo_por_piscina.c[col_piscina]) & (
                        tabla.c[col_fecha] == ultimo_por_piscina.c["ultima_fecha"])
                    )
                    .where(
                        tabla.c[col_empresa] == empresa,
                        tabla.c[col_sector] == sector,
                        tabla.c[col_corrida] == corrida
                    )
                    .subquery()
                )
                # Solo piscinas activas en su ultimo registro
                q = (
                    select(distinct(ultimo_estado.c[col_piscina]))
                    .where(
                        ~ultimo_estado.c[col_obs].in_(vals_liquidada) |
                        ultimo_estado.c[col_obs].is_(None)
                    )
                )
                r = session.execute(q.order_by(ultimo_estado.c[col_piscina])).fetchall()
            else:
                q = select(distinct(tabla.c[col_piscina])).where(
                    tabla.c[col_empresa] == empresa,
                    tabla.c[col_sector] == sector,
                    tabla.c[col_corrida] == corrida
                )
                r = session.execute(q.order_by(tabla.c[col_piscina])).fetchall()
            piscinas = [{"label": x[0], "value": x[0]} 
                        for x in r if x[0] and x[0] != "Total Lote"]
            return [{"label": "Total Lote", "value": "Total Lote"}] + piscinas
                         

    # ─── DATOS REALES ───────────────────────────────────────────────

    def obtener_datos_grafica(self, empresa: str, sector: str,
                               corrida: str, piscinas: list,
                               col_eje_x: str, cols_metricas: dict,
                               tabla=None,
                               col_empresa="EMPRESA",
                               col_sector="CENTRO DE PRODUCCION",
                               col_corrida="CORRIDA",
                               col_piscina="CENTRO DE COSTO",
                               col_obs="OBSERVACIONES"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            cols = [
                tabla.c[col_eje_x],
                tabla.c[col_obs],
                tabla.c[col_piscina],
                *[tabla.c[col] for col in cols_metricas.values()]
            ]
            q = select(*cols).where(
                tabla.c[col_empresa] == empresa,
                tabla.c[col_sector] == sector,
                tabla.c[col_corrida] == corrida,
            )
            
            q = q.where(tabla.c[col_piscina].in_(piscinas))
            #q = q.order_by(tabla.c[col_piscina], tabla.c[col_eje_x])
            q = q.order_by(tabla.c["FECHA CORTE"], tabla.c[col_piscina])
            r = session.execute(q).fetchall()
            return [dict(x._mapping) for x in r]

    # ─── ESTÁNDAR ───────────────────────────────────────────────────

    def obtener_estandar_vigente(self, tabla=None, col_fecha="fecha"):
        tabla = tabla or estandares_curva
        with get_session() as session:
            r = session.execute(
                tabla.select()
                .order_by(tabla.c[col_fecha].desc())
                .limit(1)
            ).fetchone()
            return dict(r._mapping) if r else None

    def obtener_estandar_vigente_empresa_sector(self, empresa: str, sector: str,
                                             tabla=None, col_fecha="fecha"):
        tabla = tabla or estandares_curva
        with get_session() as session:
            r = session.execute(
                tabla.select()
                .where(tabla.c.empresa == empresa)
                .where(tabla.c.sector == sector)
                .order_by(tabla.c[col_fecha].desc())
                .limit(1)
            ).fetchone()
        # Si no hay para esa empresa/sector cae al vigente general
            if not r:
                r = session.execute(
                    tabla.select()
                    .order_by(tabla.c[col_fecha].desc())
                    .limit(1)
                ).fetchone()
            return dict(r._mapping) if r else None

    # ─── PROYECCIÓN ─────────────────────────────────────────────────

    def calcular_proyeccion(self, dias: list, valores: list,
                             n_puntos: int = 3, intervalo: int = 7):
        if len(dias) < 2:
            return [], []
        x = np.array(dias, dtype=float)
        y = np.array(valores, dtype=float)
        coef   = np.polyfit(x, y, 1)
        ultimo = dias[-1]
        dias_p = [ultimo + intervalo * (i + 1) for i in range(n_puntos)]
        vals_p = [float(np.polyval(coef, d)) for d in dias_p]
        return dias_p, vals_p

    def es_liquidada(self, records: list,
                     col_obs="OBSERVACIONES",
                     col_piscina="CENTRO DE COSTO",
                     vals_liquidada=None) -> bool:
        vals_liquidada = vals_liquidada or ["PESCA", "LIQUIDADA"]
        for r in records:
            obs     = (r.get(col_obs) or "").upper().strip()
            piscina = (r.get(col_piscina) or "").upper().strip()
            if obs in [v.upper() for v in vals_liquidada]:
                return True
            if piscina == "TOTAL LOTE" and obs == "LIQUIDADA":
                return True
        return False
    
    def obtener_cap_real(self, empresa: str, sector: str,
                     corrida: str, piscinas: list,
                     tabla=None,
                     col_empresa="EMPRESA",
                     col_sector="CENTRO DE PRODUCCION",
                     col_corrida="CORRIDA",
                     col_piscina="CENTRO DE COSTO",
                     col_eje_x="EDAD (EN PISCINA)",
                     col_mano_obra="MANO OBRA",
                     col_insumos="INSUMOS",
                     col_indirecto="COSTO INDIRECTO",
                     col_hectareas="HECTAREAJE"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            cols = [
                tabla.c[col_eje_x],
                tabla.c[col_piscina],
                tabla.c[col_mano_obra],
                tabla.c[col_insumos],
                tabla.c[col_indirecto],
                tabla.c[col_hectareas],
            ]
            q = select(*cols).where(
                tabla.c[col_empresa] == empresa,
                tabla.c[col_sector] == sector,
                tabla.c[col_corrida] == corrida,
            )
            if "Total Lote" not in piscinas:
                q = q.where(tabla.c[col_piscina].in_(piscinas))
            q = q.order_by(tabla.c[col_piscina], tabla.c[col_eje_x])
            r = session.execute(q).fetchall()
            records = [dict(x._mapping) for x in r]

        # Calcular CAP real por registro
        # CAP = (mano_obra + insumos + costo_indirecto) / (hectareas * dias)
            resultados = []
            for rec in records:
                dias = rec.get(col_eje_x, 0)
                ha   = rec.get(col_hectareas, 1)
                if dias and ha and dias > 0 and ha > 0:
                    cap = (
                        (float(rec.get(col_mano_obra, 0) or 0) +
                         float(rec.get(col_insumos, 0) or 0) +
                         float(rec.get(col_indirecto, 0) or 0))
                        / (ha * dias)
                    )
                    resultados.append({
                        "piscina": rec.get(col_piscina),
                        "dias": dias,
                        "cap_real": round(cap, 4)
                    })
            return resultados
        
    def obtener_lb_ha_dia(self, empresa, sector, corrida, piscinas,
                          tabla=None,
                          col_empresa="EMPRESA",
                          col_sector="CENTRO DE PRODUCCION",
                          col_corrida="CORRIDA",
                          col_piscina="CENTRO DE COSTO",
                          col_eje_x="EDAD (EN PISCINA)",
                          col_lb_ha="LIBRAS DE CAMARON X HECTAREA"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            cols = [
                tabla.c[col_eje_x],
                tabla.c[col_piscina],
                tabla.c[col_lb_ha],
            ]
            q = select(*cols).where(
                tabla.c[col_empresa] == empresa,
                tabla.c[col_sector] == sector,
                tabla.c[col_corrida] == corrida,
                )
            if "Total Lote" not in piscinas:
                q = q.where(tabla.c[col_piscina].in_(piscinas))
            q = q.order_by(tabla.c[col_piscina], tabla.c[col_eje_x])
            r = session.execute(q).fetchall()
            records = [dict(x._mapping) for x in r]
            
            resultados = []
            for rec in records:
                dias   = rec.get(col_eje_x, 0)
                lb_ha  = rec.get(col_lb_ha, 0)
                if dias and lb_ha and dias > 0:
                    resultados.append({
                        "piscina": rec.get(col_piscina),
                        "dias": dias,
                        "lb_ha_dia": round(float(lb_ha) / float(dias), 4)
                    })
            return resultados
            
    def obtener_hectareas(self, empresa: str, sector: str,
                      corrida: str, piscinas: list,
                      tabla=None,
                      col_empresa="EMPRESA",
                      col_sector="CENTRO DE PRODUCCION",
                      col_corrida="CORRIDA",
                      col_piscina="CENTRO DE COSTO",
                      col_hectareas="HECTAREAJE"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            cols = [
                tabla.c[col_piscina],
                tabla.c[col_hectareas],
            ]
            q = select(*cols).where(
                tabla.c[col_empresa] == empresa,
                tabla.c[col_sector] == sector,
                tabla.c[col_corrida] == corrida,
            )
            if "Total Lote" not in piscinas:
                q = q.where(tabla.c[col_piscina].in_(piscinas))
            q = q.limit(1)
            r = session.execute(q).fetchone()
            return float(r._mapping[col_hectareas]) if r else 1.0
        
    def obtener_datos_venta(self, empresa: str, sector: str,
                         corrida: str, piscinas: list,
                         tabla=None,
                         col_empresa="EMPRESA",
                         col_sector="CENTRO DE PRODUCCION",
                         col_corrida="CORRIDA",
                         col_piscina="CENTRO DE COSTO",
                         col_eje_x="EDAD (EN PISCINA)",
                         col_venta_pesca="VENTA PESCA",
                         col_venta_raleo="VENTA RALEO",
                         col_biomasa_proy="BIOMASA PROYECTADA",
                         col_gramos="GRAMOS PROMEDIO",
                         col_venta_proyectada="VENTA PROYECTADA"):
        tabla = tabla or costos_semanales
        with get_session() as session:
            cols = [
                tabla.c[col_eje_x],
                tabla.c[col_piscina],
                tabla.c[col_venta_pesca],
                tabla.c[col_venta_raleo],
                tabla.c[col_biomasa_proy],
                tabla.c[col_gramos],
                tabla.c[col_venta_proyectada],
                ]
            q = select(*cols).where(
                tabla.c[col_empresa] == empresa,
                tabla.c[col_sector] == sector,
                tabla.c[col_corrida] == corrida,
            )
            if "Total Lote" not in piscinas:
                q = q.where(tabla.c[col_piscina].in_(piscinas))
            q = q.order_by(tabla.c[col_piscina], tabla.c[col_eje_x])
            r = session.execute(q).fetchall()
            return [dict(x._mapping) for x in r]
            
            
            
            
            
            
            
            
            
            
            
            
            