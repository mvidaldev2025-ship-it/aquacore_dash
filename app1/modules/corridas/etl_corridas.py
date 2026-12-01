import pandas as pd
import re
import unicodedata
from typing import Dict, Iterable,Union,List,Optional,Literal,Mapping,Any

#=============================================================
#-Clase para tener las herramientas que van a ir al procesador
#=============================================================
class TransformadorCorridas:
    def extraer_metadatos(self,df):
        empresa=df.iloc[0,0]
        f_desde=df.iloc[3,1]
        f_hasta=df.iloc[4,1]
        if isinstance(empresa,tuple):
            empresa=empresa[0]
        return str(empresa), str(f_desde),str(f_hasta)
    
    def filtrar_columnas(self,df, columnas, modo="excluir"):
        df = df.copy()
        if modo == "excluir":
            df = df.drop(columns=columnas, errors="ignore")
        elif modo == "incluir":
            cols_existentes = [c for c in columnas if c in df.columns]
            df = df[cols_existentes]
        return df
    
    def eliminar_filas(self,df,n_filas=6):
        return df.iloc[n_filas:].reset_index(drop=True)
    
    def detectar_fila_encabezado(self, df, texto="Centro de producci"):
        for i in range(len(df)):
            if df.iloc[i].astype(str).str.contains(texto, na=False).any():
                return i
        return 6  
    
    def establecer_encabezados(self,df,fila_encabezado=0):
        df.columns=df.iloc[fila_encabezado]
        return df.iloc[fila_encabezado+1:].reset_index(drop=True)
    
    def limpiar_encabezados(self,df):
        def limpiar(texto):
            texto=str(texto).strip()
            texto=unicodedata.normalize('NFKD',texto)
            texto=texto.encode('ascii','ignore').decode('ascii')
            texto=texto.upper()
            return texto
        df.columns=[limpiar(c) for c in df.columns]
        return df
    
    def filtrar_fila_por_valor(self,df, filtro_dict):
        """
        Elimina ilas donde la columnas sea igual a un valor
        filtro_dict = {"COLUMNA": "valor_a_eliminar"}
        """
        df=df.copy()
        for col, valor in filtro_dict.items():
            if col in df.columns:
                df=df[df[col]!=valor]
                df=df.reset_index(drop=True)
        return df
    
    def limpiar_patron_texto(self,df,columnas, patron, reemplazo=""):
        """
            Limpia un patrón regex en las columnas indicadas
            patron = r'\.\d+'  → elimina decimales tipo .123
            patron = r','      → elimina comas
        """
        df=df.copy()
        for col in columnas:
            if col in df.columns:
                df[col]=df[col].str.replace(patron, reemplazo, regex=True)
        return df
    
    def renombrar_duplicadas(self,df, nombre, nuevo_nombre, ocurrence_target=1):
        """
        Busca las col duplicadas con nombre y la renombra segun la ocurrencia indicada
        
        """
        df=df.copy()
        cols=list(df.columns)
        idxs=[i for i, c in enumerate(cols) if c==nombre]
        
        if len(idxs)<=1:
            return df
        
        if ocurrence_target<0 or ocurrence_target>=len(idxs):
            return df
        
        cols[idxs[ocurrence_target]]=nuevo_nombre
        df.columns=cols
        return df
    
    def renombrar_columnas(self,df,dict_renombrar_col:Dict[str,str]):
        """
        Cambia el nombre de unas columnas por otras de un diccionario
            Args:
                Diccionario
        """
        df = df.copy()
        df = df.rename(columns={
            col: nuevo_nombre
            for col, nuevo_nombre in dict_renombrar_col.items()
            if col in df.columns
            })
        return df
    
    def aplicar_operacion_columna(self, df, columnas, operacion, valor):
        """
        Aplica una operacion aritmetica a una lista de columnas
        operacion: '*', '/', '+', '-'
        """
        df = df.copy()
        for col in columnas:
            if col not in df.columns:
                continue
            if operacion == "*":
                df[col] = df[col] * valor
            elif operacion == "/":
                df[col] = df[col] / valor
            elif operacion == "+":
                df[col] = df[col] + valor
            elif operacion == "-":
                df[col] = df[col] - valor
        return df
    
    def crear_columnas(self,df,columnas,default=0):
        """
        columnas puede ser diccionario o lista
            - Si columnas es lista -> crea columnas faltantes con default
            - Si columnas es dict -> crea columnas faltantes con el valor del dict
            ej: {"ColA": 0, "ColB": "", "ColC": None}
        """
        df = df.copy()
        if isinstance(columnas,dict):
            for col,val in columnas.items():
                if col not in df.columns:
                    df[col]=val
        else:
            for col in columnas:
                if col not in df.columns:
                    df[col]=default
        return df
    
    def orden_columnas(self, df, columnas, default=0):
        """
        CEOFO - O: Ordenar columnas
        - Reordena segun la lista
        - Si una columna de la lista no existe la crea con default
        - Imprime aviso en consola si hay columnas faltantes
        """
        df = df.copy()
        faltantes = [c for c in columnas if c not in df.columns]
    
        # Crear faltantes
        for col in faltantes:
            df[col] = default
    
        # Reordenar
        df = df[columnas]
    
        # Aviso en consola
        if faltantes:
            print(f"[AVISO] Columnas creadas automaticamente ({len(faltantes)}): "
                  + ", ".join(map(str, faltantes)))
    
        return df
    
    def tipo_datos_columna(self, df, tipos_datos_col, default_type="float", coerce=True):
        """
        Convierte columnas a sus tipos de datos según diccionario
        tipos_datos_col = {"COLUMNA": "float", "FECHA": "datetime", ...}
        default_type: tipo por defecto para columnas no especificadas
        """
        df = df.copy()
        for col in df.columns:
            tipo = tipos_datos_col.get(col, default_type)
            s = df[col]
            try:
                if tipo == "datetime":
                    df[col] = pd.to_datetime(s, errors="coerce" if coerce else "raise")
                elif tipo == "int":
                    df[col] = pd.to_numeric(s, errors="coerce").astype("Int64") if coerce else s.astype("int")
                elif tipo == "float":
                    df[col] = pd.to_numeric(s, errors="coerce") if coerce else s.astype("float")
                elif tipo == "bool":
                    df[col] = s.astype("boolean")
                elif tipo in ("str", "string"):
                    df[col] = s.astype("string")
                elif tipo == "object":
                    df[col] = s.astype("object")
                elif tipo == "category":
                    df[col] = s.astype("category")
            except Exception:
                pass
        return df
    
    def ordenar_filas(self,df, columnas, ascending=True):
        """
        Parameters
        ----------
        df : dataframe
            el dataframe que tenemos.
        columnas : list
            ordenar la fila a la que se van a referir para ordenar.
        ascending : True-ascendente, false-descendente

        Returns-df
        -------
        None.

        """
        df=df.copy()
        columas_validas=[c for c in columnas if c in df.columns]
        if columas_validas:
            df=df.sort_values(
                by = columas_validas,
                ascending=ascending
                ).reset_index(drop=True)
        return df
    
    def calcular_dias_piscina(self, df, 
                           col_observaciones="OBSERVACIONES",
                           col_fecha_pesca="FECHA PESCA",
                           col_fecha_siembra="FECHA SIEMBRA",
                           col_fecha_corte="FECHA CORTE",
                           col_destino="EDAD (EN PISCINA)"):
        """
        

        Parameters
        ----------
        df : TYPE
            DESCRIPTION.
        col_observaciones : TYPE, optional
            DESCRIPTION. The default is "OBSERVACIONES".
        col_fecha_pesca : TYPE, optional
            DESCRIPTION. The default is "FECHA PESCA".
        col_fecha_siembra : TYPE, optional
            DESCRIPTION. The default is "FECHA SIEMBRA".
        col_fecha_corte : TYPE, optional
            DESCRIPTION. The default is "FECHA CORTE".
        col_destino : TYPE, optional
            DESCRIPTION. The default is "EDAD (EN PISCINA)".

        Returns
        -------
        None.

        """
        df = df.copy()
        df[col_destino] = None
        mask_pesca = df[col_observaciones] == "PESCA"
        
        df.loc[mask_pesca, col_destino] = (
            pd.to_datetime(df.loc[mask_pesca, col_fecha_pesca]) -
            pd.to_datetime(df.loc[mask_pesca, col_fecha_siembra])
            ).dt.days + 1
        df.loc[~mask_pesca, col_destino] = (
            pd.to_datetime(df.loc[~mask_pesca, col_fecha_corte]) -
            pd.to_datetime(df.loc[~mask_pesca, col_fecha_siembra])
            ).dt.days + 1
        return df
    
    def estandarizar_sectores(self, df, columna="CENTRO DE PRODUCCION", mapa=None):
        """Reemplaza nombres de sectores por sus equivalentes estandarizados"""
        if mapa is None:
            mapa = {"1HY": "HY1"}
        df = df.copy()
        if columna in df.columns:
            df[columna] = df[columna].replace(mapa)
        return df
        
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    