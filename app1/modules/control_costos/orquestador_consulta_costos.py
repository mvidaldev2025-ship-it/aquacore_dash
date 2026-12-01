# modules/control_costos/orquestador_consulta_costos.py
import pandas as pd
from modules.control_costos.procesador_consulta_costos import ProcesadorConsultaCostos


class OrquestadorConsultaCostos:

    def obtener_empresas(self):
        procesador = ProcesadorConsultaCostos()
        procesador.procesar()
        return [{"label": e, "value": e} for e in procesador.empresas]

    def obtener_sectores(self, empresa):
        procesador = ProcesadorConsultaCostos(empresa=empresa)
        procesador.procesar()
        return [{"label": s, "value": s} for s in procesador.sectores]

    def obtener_fechas_corte(self, empresa, sector):
        procesador = ProcesadorConsultaCostos(empresa=empresa, sector=sector)
        procesador.procesar()
        return [{"label": f, "value": f} for f in procesador.fechas_corte]

    def consultar(self, empresa, sector, fecha_corte):
        procesador = ProcesadorConsultaCostos(
            empresa=empresa,
            sector=sector,
            fecha_corte=fecha_corte
        )
        procesador.procesar()
        df = procesador.df_resultado
        if df is None or df.empty:
            return pd.DataFrame()
        df = df.drop(columns=["id", "fecha_carga", "ESTADO"], errors="ignore")
        return df