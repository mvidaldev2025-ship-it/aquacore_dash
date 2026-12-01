# modules/compras_k/componentes/crud_reglas_sector/boton_guardar_bd_rs/etl_db_reglas_sector.py
from database.db import get_session
from database.models_tablas import compras_k_reglas_sector


class EtlDbReglasSector:

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                compras_k_reglas_sector.select()
                .order_by(
                    compras_k_reglas_sector.c.empresa.asc(),
                    compras_k_reglas_sector.c.bodega.asc()
                )
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            r = session.execute(
                compras_k_reglas_sector.select()
                .where(compras_k_reglas_sector.c.id == id)
            ).fetchone()
            return dict(r._mapping) if r else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(compras_k_reglas_sector.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                compras_k_reglas_sector.update()
                .where(compras_k_reglas_sector.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                compras_k_reglas_sector.delete()
                .where(compras_k_reglas_sector.c.id == id)
            )
            session.commit()

    def insertar_masivo(self, lista_datos: list):
        with get_session() as session:
            session.execute(compras_k_reglas_sector.insert(), lista_datos)
            session.commit()

    def obtener_empresas_unicas(self):
        with get_session() as session:
            r = session.execute(
                compras_k_reglas_sector.select()
                .with_only_columns(compras_k_reglas_sector.c.empresa)
                .distinct()
                .order_by(compras_k_reglas_sector.c.empresa.asc())
            ).fetchall()
            return [x[0] for x in r if x[0]]