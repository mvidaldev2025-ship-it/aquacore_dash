# modules/compras_k/componentes/crud_reglas_categoria/boton_guardar_bd_rc/etl_db_reglas_categoria_rc.py
from sqlalchemy import func
from database.db import get_session
from database.models_tablas import compras_k_reglas_categoria


class EtlDbReglasCategoriaRc:

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                compras_k_reglas_categoria.select()
                .order_by(compras_k_reglas_categoria.c.prioridad.asc())
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def _siguiente_prioridad(self, session):
        r = session.execute(
            func.max(compras_k_reglas_categoria.c.prioridad)
        ).scalar()
        return (r or 0) + 1

    def insertar(self, datos: dict):
        with get_session() as session:
            datos["prioridad"] = self._siguiente_prioridad(session)
            session.execute(compras_k_reglas_categoria.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                compras_k_reglas_categoria.update()
                .where(compras_k_reglas_categoria.c.id == id)
                .values(**datos)
            )
            session.commit()

    def eliminar(self, ids: list):
        with get_session() as session:
            session.execute(
                compras_k_reglas_categoria.delete()
                .where(compras_k_reglas_categoria.c.id.in_(ids))
            )
            session.commit()

    def insertar_masivo(self, lista_datos: list):
        with get_session() as session:
            siguiente = self._siguiente_prioridad(session)
            for i, d in enumerate(lista_datos):
                d["prioridad"] = siguiente + i
            session.execute(
                compras_k_reglas_categoria.insert(),
                lista_datos
            )
            session.commit()
            
    # AGREGAR en etl_db_reglas_categoria_rc.py
    def obtener_empresas_unicas(self):
        with get_session() as session:
            r = session.execute(
                compras_k_reglas_categoria.select()
                .with_only_columns(compras_k_reglas_categoria.c.empresa)
                .distinct()
                .order_by(compras_k_reglas_categoria.c.empresa.asc())
            ).fetchall()
            return [x[0] for x in r]
        
    def actualizar_tipo_por_empresa(self, empresa: str, tipo_empresa: str):
        with get_session() as session:
            session.execute(
                compras_k_reglas_categoria.update()
                .where(compras_k_reglas_categoria.c.empresa == empresa)
                .values(tipo_empresa=tipo_empresa)
            )
            session.commit()