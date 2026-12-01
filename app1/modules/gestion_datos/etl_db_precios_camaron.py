# modules/gestion_datos/etl_db_precios_camaron.py
from database.db import get_session
from database.models_tablas import precios_camaron


class EtlDbPreciosCamaron:

    def obtener_todos(self):
        with get_session() as session:
            resultado = session.execute(
                precios_camaron.select().order_by(
                    precios_camaron.c.empacadora.asc(),
                    precios_camaron.c.fecha.desc(),
                    precios_camaron.c.tipo.asc(),
                    precios_camaron.c.gr_min.asc()
                )
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_por_empacadora_fecha(self, empacadora: str, fecha: str):
        with get_session() as session:
            resultado = session.execute(
                precios_camaron.select()
                .where(precios_camaron.c.empacadora == empacadora)
                .where(precios_camaron.c.fecha == fecha)
                .order_by(precios_camaron.c.tipo.asc(),
                          precios_camaron.c.gr_min.asc())
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_vigente_empacadora(self, empacadora: str):
        with get_session() as session:
            sub = session.execute(
                precios_camaron.select()
                .where(precios_camaron.c.empacadora == empacadora)
                .order_by(precios_camaron.c.fecha.desc())
                .limit(1)
            ).fetchone()
            if not sub:
                return []
            fecha_max = sub._mapping["fecha"]
            resultado = session.execute(
                precios_camaron.select()
                .where(precios_camaron.c.empacadora == empacadora)
                .where(precios_camaron.c.fecha == fecha_max)
                .order_by(precios_camaron.c.tipo.asc(),
                          precios_camaron.c.gr_min.asc())
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_lotes(self):
        """Retorna un registro por empacadora+fecha para la tabla resumen"""
        with get_session() as session:
            resultado = session.execute(
                precios_camaron.select()
                .order_by(
                    precios_camaron.c.fecha.desc(),      # ← primero fecha global desc
                    precios_camaron.c.empacadora.asc()
                )
            ).fetchall()
            vistos = set()
            lotes = []
            for r in resultado:
                emp   = r._mapping["empacadora"]
                fecha = str(r._mapping["fecha"])[:10]   # normalizar a string YYYY-MM-DD
                key   = (emp, fecha)
                if key not in vistos:
                    vistos.add(key)
                    d = dict(r._mapping)
                    d["fecha"] = fecha                  # siempre string normalizado
                    lotes.append(d)
            return lotes

    def insertar_lote(self, registros: list):
        """Inserta todas las tallas de un lote de golpe"""
        with get_session() as session:
            session.execute(precios_camaron.insert(), registros)
            session.commit()

    def borrar_lote(self, empacadora: str, fecha: str):
        """Borra todas las tallas de un empacadora+fecha"""
        with get_session() as session:
            session.execute(
                precios_camaron.delete()
                .where(precios_camaron.c.empacadora == empacadora)
                .where(precios_camaron.c.fecha == fecha)
            )
            session.commit()