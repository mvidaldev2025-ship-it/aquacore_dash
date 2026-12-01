import pandas as pd
import numpy as np

class EtlReporteCorridas:
    """
        ETL secundario para reportes de corridas.
        Cada método trabaja sobre un solo df.
    """
    def agregar_fila_vacia(self,df):
        """
            Agrega fila vacía al final del df para totales.
        """
        df = df.copy()
        fila_vacia=pd.Series([None]*df.shape[1],index=df.columns)
        return pd.concat([df,fila_vacia.to_frame().T],ignore_index=True)
        
    def rellenar_hacia_abajo(self,df,columnas):
        """
        Rellena hacia abajo columnas indicadas.
        """
        df =df.copy()
        for col in columnas:
            if col in df.columns:
                df[col]=df[col].ffill()
        return df
    
    def agregar_texto_ultima_fila(self,df,columna, texto):
        """
            Coloca un texto en la última fila de una columna.
            columna: columna donde colocar el texto
            texto: texto a colocar
            """
        df=df.copy()
        if columna in df.columns:
            df.at[df.index[-1],columna]=texto
        return df
    
    def rellenar_max_ultima_fila(self,df,columnas):
        """
        Coloca el valor máximo en la última fila de columnas indicadas.
        Ignora nulos al calcular el máximo.
        """
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                serie = df[col].iloc[:-1]
                try:
                 # Intentar como datetime
                    serie_dt = pd.to_datetime(serie, errors="coerce")
                    if serie_dt.notna().any():
                        df.at[df.index[-1], col] = serie_dt.max(skipna=True)
                        continue
                # Intentar como numérico
                    serie_num = pd.to_numeric(serie, errors="coerce")
                    if serie_num.notna().any():
                        df.at[df.index[-1], col] = serie_num.max(skipna=True)
                except Exception:
                    pass
        return df
    
    
    def rellenar_max_valor_ultima_fila(self,df,columnas):
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                serie = df[col].iloc[:-1]
                serie_num = pd.to_numeric(serie,errors="coerce")
                if serie_num.notna().any():
                    df.at[df.index[-1],col]=serie_num.max(skipna=True)
        return df
    
    def rellenar_max_fecha_ultima_fila(self,df,columnas):
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                serie = pd.to_datetime(df[col].iloc[:-1], errors="coerce")
                if serie.notna().any():
                    df.at[df.index[-1], col] = serie.max(skipna=True)
        return df
                
    
    
    def rellenar_min_ultima_fila(self, df, columnas):
        """
        Coloca el valor mínimo en la última fila de columnas indicadas.
        Ignora nulos al calcular el mínimo.
        """
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                serie = df[col].iloc[:-1]
                # Intentar como datetime primero
                serie_dt = pd.to_datetime(serie, errors="coerce")
                if serie_dt.notna().any():
                    df.at[df.index[-1], col] = serie_dt.min(skipna=True)
                    continue
                # Si no, intentar como numérico
                serie_num = pd.to_numeric(serie, errors="coerce")
                if serie_num.notna().any():
                    df.at[df.index[-1], col] = serie_num.min(skipna=True)
        return df
    
    def calcular_dias_entre_fechas(self, df,
                                col_destino="EDAD (EN PISCINA)",
                                col_fecha_inicio="FECHA SIEMBRA",
                                col_fecha_pesca="FECHA PESCA",
                                col_fecha_corte="FECHA CORTE",
                                col_observacion="OBSERVACIONES",
                                valor_pesca="PESCA"):
        """
        Calcula dias entre fechas segun observacion.
        Recalcula toda la columna excepto la última fila.
        """
        df = df.copy()
        cols_necesarias = [col_fecha_inicio, col_fecha_pesca,
                       col_fecha_corte, col_observacion]
        if col_destino not in df.columns:
            return df
        if not all(c in df.columns for c in cols_necesarias):
            return df

        for i in range(len(df) - 1):
            fecha_inicio = pd.to_datetime(df.at[i, col_fecha_inicio], errors="coerce")
            fecha_pesca  = pd.to_datetime(df.at[i, col_fecha_pesca],  errors="coerce")
            fecha_corte  = pd.to_datetime(df.at[i, col_fecha_corte],  errors="coerce")
            observacion  = str(df.at[i, col_observacion]).upper()

            if pd.notna(fecha_inicio):
                if valor_pesca in observacion and pd.notna(fecha_pesca):
                    df.at[i, col_destino] = (fecha_pesca - fecha_inicio).days + 1
                elif pd.notna(fecha_corte):
                    df.at[i, col_destino] = (fecha_corte - fecha_inicio).days + 1
        return df
    
    def colocar_observacion(self, df, 
                            col_observacion="OBSERVACIONES",
                            valor_pesca="PESCA",
                            texto_liquidada="LIQUIDADA",
                            texto_en_proceso="En Proceso"):
        """
        Coloca en la última fila:
            - LIQUIDADA si todas las filas anteriores tienen PESCA
            - En Proceso si alguna no tiene PESCA
        """
        df = df.copy()
        if col_observacion in df.columns and not df.empty:
            obs_sin_ultima = df[col_observacion].iloc[:-1].astype(str).str.upper()
            estado = texto_liquidada if all(obs_sin_ultima == valor_pesca) else texto_en_proceso
            df.at[df.index[-1], col_observacion] = estado
        return df
        
    def sumar_columnas(self, df, columnas):
        """
        Suma verticalmente columnas indicadas y coloca
        el resultado en la última fila.
        Excluye la última fila del cálculo.
        """
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                serie = pd.to_numeric(df[col].iloc[:-1], errors="coerce")
                resultado = serie.sum(skipna=True)
                # Convertir según el tipo de la columna
                if pd.api.types.is_string_dtype(df[col]):
                    df.at[df.index[-1], col] = str(resultado)
                else:
                    df.at[df.index[-1], col] = resultado
        return df
    
    def calcular_sobrevivencia(self, df,
                            col_destino="SOBREVIVENCIA (TRANSFERIDA)",
                            col_larvas_actuales="LARVAS (ACTUALES)",
                            col_lv_cosecha="SOBREVIVENCIA (LOTE)|LV COSECHA",
                            col_larvas_transferidas="LARVAS (TRANSFERIDAS)"):
        """
        Calcula sobrevivencia transferida:
        (larvas actuales + lv cosecha) / larvas transferidas
        """
        df = df.copy()
        cols = [col_larvas_actuales, col_lv_cosecha, col_larvas_transferidas]
        if all(c in df.columns for c in cols):
            df[col_destino] = (
                df[col_larvas_actuales] + df[col_lv_cosecha]
            ) / df[col_larvas_transferidas]
        return df
    
    def operar_columnas(self, df, columna_nueva, col_a, operacion, col_b):
        """
        Opera entre dos columnas y guarda resultado en columna_nueva.
        operacion: '*', '/', '+', '-'
        - Si col_b es nulo → NaN
        - Si col_b es 0 y operacion es '/' → 0
        """
        df = df.copy()
        if col_a in df.columns and col_b in df.columns:
            if operacion == "/":
                df[columna_nueva] = np.where(
                    df[col_b].isna(), np.nan,
                    np.where(
                        df[col_b] == 0, 0,
                        df[col_a] / np.where(df[col_b] == 0, np.nan, df[col_b])
                    )
                )
            elif operacion == "*":
                df[columna_nueva] = df[col_a] * df[col_b]
            elif operacion == "+":
                df[columna_nueva] = df[col_a] + df[col_b]
            elif operacion == "-":
                df[columna_nueva] = df[col_a] - df[col_b]
        return df
    
    def operar_multiples_columnas(self, df, columna_nueva, columnas, operacion):
        """
        Opera entre múltiples columnas y guarda en columna_nueva.
        operacion: '+', '-', '*'
        """
        df = df.copy()
        cols_existentes = [c for c in columnas if c in df.columns]
        if not cols_existentes:
            return df
     
        if operacion == "+":
            df[columna_nueva] = df[cols_existentes].sum(axis=1)
        elif operacion == "*":
            df[columna_nueva] = df[cols_existentes].prod(axis=1)
        elif operacion == "-":
            df[columna_nueva] = df[cols_existentes[0]]
            for col in cols_existentes[1:]:
                df[columna_nueva] -= df[col]
        return df
    
    
    def formatear_fechas(self, df, columnas, formato="%d/%m/%Y"):
        """
        Formatea columnas datetime a string sin hora.
        """
        df = df.copy()
        for col in columnas:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime(formato)
        return df
    
        
    def transponer(self, df):
        """
            Transpone el df — filas se vuelven columnas.
            """
        return df.T
    
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        