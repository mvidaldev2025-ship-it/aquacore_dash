# modules/gestion_datos/orquestador_estandares.py
import pandas as pd
from modules.gestion_datos.procesador_estandares import ProcesadorEstandares


class OrquestadorEstandares:

    def obtener_empresas(self):
        procesador = ProcesadorEstandares()
        procesador.procesar()
        return [{"label": e, "value": e} for e in procesador.empresas]

    def obtener_sectores(self, empresa):
        procesador = ProcesadorEstandares(empresa=empresa)
        procesador.procesar()
        return [{"label": s, "value": s} for s in procesador.sectores]

    def consultar(self, empresa, sector):
        procesador = ProcesadorEstandares(empresa=empresa, sector=sector)
        procesador.procesar()
        df = procesador.df
        if df is None or df.empty:
            return []
        records = df.to_dict("records")
        return [{**r, "__row_id": i} for i, r in enumerate(records)]

    def insertar(self, empresa, sector, item, direccion, valor, fecha_vigencia):
        procesador = ProcesadorEstandares()
        procesador.insertar(empresa, sector, item, direccion, valor, fecha_vigencia)

    def actualizar(self, id_registro, empresa, sector, item, direccion, valor, fecha_vigencia):
        procesador = ProcesadorEstandares()
        procesador.actualizar(id_registro, empresa, sector, item, direccion, valor, fecha_vigencia)

    def eliminar(self, id_registro):
        procesador = ProcesadorEstandares()
        procesador.eliminar(id_registro)