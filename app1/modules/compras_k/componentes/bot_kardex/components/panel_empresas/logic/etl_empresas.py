# modules/compras_k/componentes/bot_kardex/components/panel_empresas/logic/etl_empresas.py
from database.db import get_session
from database.models_tablas import empresas_bot


class EtlEmpresasKardex:

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                empresas_bot.select().order_by(empresas_bot.c.nombre.asc())
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def obtener_lista_nombres(self):
        records = self.obtener_todos()
        return [r.get("nombre") for r in records if r.get("nombre")]