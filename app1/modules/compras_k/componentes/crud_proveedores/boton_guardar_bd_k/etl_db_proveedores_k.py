from database.db import get_session
from database.models_tablas import compras_k_proveedores


class EtlDbProveedoresK:

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                compras_k_proveedores.select()
                .order_by(compras_k_proveedores.c.nombre.asc())
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def obtener_por_ruc(self, ruc: str):
        with get_session() as session:
            r = session.execute(
                compras_k_proveedores.select()
                .where(compras_k_proveedores.c.n_identificacion == ruc)
            ).fetchone()
            return dict(r._mapping) if r else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(compras_k_proveedores.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                compras_k_proveedores.update()
                .where(compras_k_proveedores.c.id == id)
                .values(**datos)
            )
            session.commit()
            
    def insertar_masivo(self, lista_datos: list):
        with get_session() as session:
            session.execute(
                compras_k_proveedores.insert(),
                lista_datos
            )
            session.commit()