import pandas as pd
import re
import unicodedata
from typing import Dict, Iterable,Union,List,Optional,Literal,Mapping,Any


class TransformadorCostos:
    
    def eliminar_filas_nan(self,df):
        """
        

        Parameters
        ----------
        df : TYPE
            toma los df y de la primera columna elimina las filas que tienen nan

        Returns
        -------
        df

        """
        df=df.copy()
        df=df[df[0].notna()].reset_index(drop=True)
        return df
    
    def eliminar_columnas_vacias(self,df):
        """
        Busca en la primera fila la primera columna sin valor
        y elimina desde esa columna hasta el final.
        """
        df = df.copy()
        for col in df.columns:
            if pd.isna(df.iloc[0][col]):
                df=df.iloc[:,:col]
                break
        return df
    
    def eliminar_filas_desde_valor(self, df, valor="Costo Balanceado (Lb)"):
        """
        Busca en la columna 0 el valor indicado y elimina
        todas las filas desde ese valor hasta el final.
        Solo nos quedamos con las filas anteriores a ese valor.
        """
        df = df.copy()
        for i, val in enumerate(df[0]):
            if val == valor:
                df = df.iloc[:i+1]
                break
        return df.reset_index(drop=True)
    
    def transponer(self,df):
        """
        Setea la primera columna como indice (nombres de campos),
        transpone el df y resetea el indice.
        """
        
        df = df.copy()
        df = df.set_index(0)
        df = df.T.reset_index(drop=True)
        return df
    
    def limpiar_encabezados(self,df):
        def limpiar(texto):
            texto=str(texto).strip()
            texto=unicodedata.normalize('NFKD',texto)
            texto=texto.encode('ascii','ignore').decode('ascii')
            texto=texto.upper()
            return texto
        df.columns=[limpiar(c) for c in df.columns]
        return df    
    
    
    
    
    
    
    
    
    
    
    