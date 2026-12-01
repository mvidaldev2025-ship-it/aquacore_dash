# modules/compras_k/componentes/carga_datos/boton_consultar_bd_k/orquestador_consultar_bd_k.py
import pandas as pd
from database.db import get_session
from database.models_tablas import compras_kardex


class OrquestadorConsultarBdK:

    def ejecutar(self):
        with get_session() as session:
            result = session.execute(compras_kardex.select()).fetchall()
            if not result:
                return []
            cols = compras_kardex.columns.keys()
            df = pd.DataFrame(result, columns=cols)
            df = df.drop(columns=["id"], errors="ignore")
            records = df.to_dict("records")
            return [{**r, "__row_id": i} for i, r in enumerate(records)]