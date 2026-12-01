# modules/proyeccion_multiple/logica/etl_pm.py
from sqlalchemy import select, distinct
from database.db import get_session
from database.models_tablas import costos_semanales


class EtlPm:

    def obtener_empresas(self):
        try:
            with get_session() as session:
                r = session.execute(
                    select(distinct(costos_semanales.c["EMPRESA"]))
                    .order_by(costos_semanales.c["EMPRESA"])
                ).fetchall()
                return [{"label": x[0], "value": x[0]} for x in r if x[0]]
        except Exception as e:
            print(f"[EtlPm] Error obtener_empresas: {e}")
            return []

    def obtener_sectores(self, empresa: str):
        try:
            with get_session() as session:
                r = session.execute(
                    select(distinct(costos_semanales.c["CENTRO DE PRODUCCION"]))
                    .where(costos_semanales.c["EMPRESA"] == empresa)
                    .order_by(costos_semanales.c["CENTRO DE PRODUCCION"])
                ).fetchall()
                return [{"label": x[0], "value": x[0]} for x in r if x[0]]
        except Exception as e:
            print(f"[EtlPm] Error obtener_sectores: {e}")
            return []

    def obtener_corridas_activas(self, empresa: str, sector: str, solo_activas: bool):
        try:
            with get_session() as session:
                r = session.execute(
                    select(distinct(costos_semanales.c["CORRIDA"]))
                    .where(costos_semanales.c["EMPRESA"] == empresa)
                    .where(costos_semanales.c["CENTRO DE PRODUCCION"] == sector)
                    .order_by(costos_semanales.c["CORRIDA"])
                ).fetchall()

                corridas_todas = [x[0] for x in r if x[0]]

                if not solo_activas:
                    return [{"label": c, "value": c} for c in corridas_todas]

                from sqlalchemy import func
                activas = []
                for corrida in corridas_todas:
                    ultimo = session.execute(
                        select(costos_semanales.c["OBSERVACIONES"])
                        .where(costos_semanales.c["EMPRESA"] == empresa)
                        .where(costos_semanales.c["CENTRO DE PRODUCCION"] == sector)
                        .where(costos_semanales.c["CORRIDA"] == corrida)
                        .where(costos_semanales.c["CENTRO DE COSTO"] == "Total Lote")
                        .order_by(costos_semanales.c["FECHA CORTE"].desc())
                        .limit(1)
                    ).fetchone()

                    if ultimo is None:
                        activas.append(corrida)
                    elif (ultimo[0] or "").strip().upper() != "LIQUIDADA":
                        activas.append(corrida)

                return [{"label": c, "value": c} for c in corridas_todas if c in activas]

        except Exception as e:
            print(f"[EtlPm] Error obtener_corridas_activas: {e}")
            return []

    def obtener_datos_actuales(self, empresa: str, sector: str, corridas: list):
        try:
            from sqlalchemy import func
            with get_session() as session:

                ultimo_por_piscina = (
                    select(
                        costos_semanales.c["CORRIDA"],
                        costos_semanales.c["CENTRO DE COSTO"],
                        func.max(costos_semanales.c["FECHA CORTE"]).label("ultima_fecha"),
                        func.min(costos_semanales.c["FECHA CORTE"]).label("primera_fecha")
                    )
                    .where(costos_semanales.c["EMPRESA"] == empresa)
                    .where(costos_semanales.c["CENTRO DE PRODUCCION"] == sector)
                    .where(costos_semanales.c["CORRIDA"].in_(corridas))
                    .where(costos_semanales.c["CENTRO DE COSTO"] != "Total Lote")
                    .group_by(
                        costos_semanales.c["CORRIDA"],
                        costos_semanales.c["CENTRO DE COSTO"]
                    )
                    .subquery()
                )

                q = (
                    select(
                        costos_semanales.c["CORRIDA"],
                        costos_semanales.c["CENTRO DE COSTO"],
                        costos_semanales.c["HECTAREAJE"],
                        costos_semanales.c["EDAD (EN PISCINA)"],
                        costos_semanales.c["GRAMOS PROMEDIO"],
                        costos_semanales.c["SOBREVIVENCIA (TRANSFERIDA)"],
                        costos_semanales.c["BIOMASA TOTAL (PESCA+PROYECTADA)"],
                        costos_semanales.c["LIBRAS DE CAMARON X HECTAREA"],
                        costos_semanales.c["COSTO LIBRA"],
                        costos_semanales.c["PRECIO ESPERADO"],
                        costos_semanales.c["COSTO TOTAL"],
                        costos_semanales.c["TOTAL VENTA (PESCA+PROYECTADA)"],
                        costos_semanales.c["RESULTADO ESPERADO"],
                        costos_semanales.c["MARGEN ESPERADO"],
                        costos_semanales.c["OBSERVACIONES"],
                        costos_semanales.c["MANO OBRA"],
                        costos_semanales.c["INSUMOS"],
                        costos_semanales.c["COSTO INDIRECTO"],
                    )
                    .join(ultimo_por_piscina, (
                        costos_semanales.c["CORRIDA"] == ultimo_por_piscina.c["CORRIDA"]) & (
                        costos_semanales.c["CENTRO DE COSTO"] == ultimo_por_piscina.c["CENTRO DE COSTO"]) & (
                        costos_semanales.c["FECHA CORTE"] == ultimo_por_piscina.c["ultima_fecha"])
                    )
                    .where(costos_semanales.c["EMPRESA"] == empresa)
                    .where(costos_semanales.c["CENTRO DE PRODUCCION"] == sector)
                    .where(costos_semanales.c["CORRIDA"].in_(corridas))
                    .order_by(
                        costos_semanales.c["CORRIDA"],
                        ultimo_por_piscina.c["primera_fecha"],
                        costos_semanales.c["CENTRO DE COSTO"]
                    )
                )

                rows = session.execute(q).fetchall()

                resultado = []
                for row in rows:
                    r = dict(row._mapping)
                    ha   = float(r.get("HECTAREAJE") or 1)
                    dias = float(r.get("EDAD (EN PISCINA)") or 1)
                    mo   = float(r.get("MANO OBRA") or 0)
                    ins  = float(r.get("INSUMOS") or 0)
                    ind  = float(r.get("COSTO INDIRECTO") or 0)
                    cap_real = round((mo + ins + ind) / (ha * dias), 4) if ha > 0 and dias > 0 else None

                    resultado.append({
                        "corrida":     r.get("CORRIDA"),
                        "piscina":     r.get("CENTRO DE COSTO"),
                        "ha":          ha,
                        "dia":         r.get("EDAD (EN PISCINA)"),
                        "gr":          r.get("GRAMOS PROMEDIO"),
                        "sob":         r.get("SOBREVIVENCIA (TRANSFERIDA)"),
                        "lb":          r.get("BIOMASA TOTAL (PESCA+PROYECTADA)"),
                        "lb_ha":       r.get("LIBRAS DE CAMARON X HECTAREA"),
                        "c_libra":     r.get("COSTO LIBRA"),
                        "p_libra":     r.get("PRECIO ESPERADO"),
                        "c_total":     r.get("COSTO TOTAL"),
                        "v_total":     r.get("TOTAL VENTA (PESCA+PROYECTADA)"),
                        "utilidad":    r.get("RESULTADO ESPERADO"),
                        "margen":      r.get("MARGEN ESPERADO"),
                        "observacion": r.get("OBSERVACIONES"),
                        "cap_real":    cap_real,
                    })

                return resultado

        except Exception as e:
            print(f"[EtlPm] Error obtener_datos_actuales: {e}")
            return []