# modules/gestion_datos/ventas_aguajes/etl_ventas_aguajes.py
import polars as pl


class EtlVentasAguajes:
    def leer_archivo(self,ruta:str)->pl.DataFrame:
        """Lee la primera hoja del archivo Excel con calamine (fastexcel)"""
        df=pl.read_excel(
            ruta,
            sheet_id=1,
            has_header=False,
            engine="calamine"
        )
        return df
    
    def extraer_metadatos(self,df:pl.DataFrame)->dict:
        """Extrae el titulo del aguaje de la fila 0"""
        titulo=str(df[0,0])
        return {"titulo":titulo}
    
    def eliminar_filas(self,df:pl.DataFrame,n_filas:int=1)->pl.DataFrame:
        """Elimina las primeras n filas
            1 fila por defecto"""
        return df.slice(n_filas)
    
    def establecer_encabezados(self,df: pl.DataFrame)->pl.DataFrame:
        """Toma la primera fila como encabezado"""
        nuevos_nombres=[str(v) for v in df.row(0)]
        df=df.slice(1)
        df=df.rename(dict(zip(df.columns,nuevos_nombres)))
        return df
    
    def limpiar_encabezados(self,df:pl.DataFrame)->pl.DataFrame:
        """Limpia y normaliza nombres de columnas"""
        import unicodedata
        def limpiar(texto):
            texto=str(texto).strip()
            texto=unicodedata.normalize('NFKD', texto)
            texto=texto.encode('ascii','ignore').decode('ascii')
            texto=texto.upper()
            return texto
        df=df.rename({col:limpiar(col) for col in df.columns})
        return df
    
    def eliminar_nulos(self,df:pl.DataFrame, columna:str="FECHA")->pl.DataFrame:
        """Elimina las filas donde la columna indicada es nula"""
        return df.filter(pl.col(columna).is_not_null())
    
    def agregar_columna_aguaje(self,df:pl.DataFrame,titulo:str)->pl.DataFrame:
        """Agrega columna Aguaje con el (0,0) extraido"""
        return df.with_columns(
            pl.lit(titulo).alias("AGUAJE")
        )
    def limpiar_tipos_object(self, df: pl.DataFrame) -> pl.DataFrame:
        """Convierte todas las columnas a String para evitar conflictos de tipo"""
        return df.with_columns([
            pl.col(col).cast(pl.Utf8, strict=False)
            for col in df.columns
        ])
    
    def normalizar_ref(self,df:pl.DataFrame)->pl.DataFrame:
        """Normaliza REF — REPAÑE y REPAÑA se convierten a PESCA"""
        return df.with_columns(
            pl.when(pl.col("REF").str.to_uppercase().str.contains("REPA"))
            .then(pl.lit("PESCA"))
            .otherwise(pl.col("REF"))
            .alias("REF")
        )
    
    def estandarizar_ref(self, df: pl.DataFrame) -> pl.DataFrame:
        """Estandariza REF — R → RALEO, P → PESCA"""
        return df.with_columns(
            pl.when(pl.col("REF").str.to_uppercase().str.starts_with("R"))
            .then(pl.lit("RALEO"))
            .when(pl.col("REF").str.to_uppercase().str.starts_with("P"))
            .then(pl.lit("PESCA"))
            .otherwise(pl.col("REF"))
            .alias("REF")
        )
    
    def tipo_datos(self,df:pl.DataFrame)->pl.DataFrame:
        """Convierte columnas a sus tipos correctos"""
        return df.with_columns([
            #pl.col("FECHA").cast(pl.Date,strict=False),
            pl.col("SECTOR").cast(pl.Utf8),
            pl.col("# PISC").cast(pl.Utf8),
            pl.col("REF").cast(pl.Utf8),
            pl.col("GR").cast(pl.Float64, strict=False),
            pl.col("GR P.").cast(pl.Float64, strict=False),
            pl.col("DESP. SOLICIT.").cast(pl.Float64, strict=False),
            pl.col("LIBRAS REM.").cast(pl.Float64, strict=False),
            pl.col("PESO PLANTA").cast(pl.Float64, strict=False),
        ])
        
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    