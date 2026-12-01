# modules/gestion_datos/exportar_lote_liquidado/procesador_lote_liq.py
import pandas as pd


class ProcesadorLoteLiq:

    def __init__(self, df):
        self.df = df.copy()

    
    def _formatear_fechas(self, df):
        columnas_fecha = ["FECHA PESCA", "FECHA DESDE", "FECHA SIEMBRA", "FECHA CORTE"]
        for col in columnas_fecha:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")
        return df

    def _calcular_tipo_proceso(self, df):
        col_obs    = "OBSERVACIONES"
        col_ini    = "LARVAS (INICIAL LOTE)"
        col_transf = "LARVAS (TRANSFERIDAS)"

        def clasificar(row):
            obs    = str(row.get(col_obs, "") or "").upper().strip()
            def safe_num(val):
                try:
                    v = pd.to_numeric(str(val).replace(',', '').strip(), errors='coerce')
                    return 0 if pd.isna(v) else float(v)
                except:
                    return 0
            ini    = safe_num(row.get(col_ini, 0))
            transf = safe_num(row.get(col_transf, 0))

            if obs == "LIQUIDADA":
                return "Total Lote"
            if ini > 0 and transf == 0:
                return "Pre"
            if ini == 0 and transf > 0:
                return "Engorde"
            if ini > 0 and transf > 0:
                return "Madre"
            return "Pre-Engorde"

        df["TIPO_PROCESO"] = df.apply(clasificar, axis=1)
        return df
    
    def procesar(self):
        self.df = self._calcular_tipo_proceso(self.df)
        self.df = self._formatear_fechas(self.df)
        return self

    def get_df(self):
        return self.df