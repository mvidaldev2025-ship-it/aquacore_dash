import polars as pl


class Etl2ComprasK:

    def eliminar_nulos(self, df: pl.DataFrame, columna: str = "PROVEEDOR") -> pl.DataFrame:
        return df.filter(pl.col(columna).is_not_null())

    def separar_columna(self, df: pl.DataFrame, columna: str, col_codigo: str) -> pl.DataFrame:
        return df.with_columns([
            pl.col(columna).str.split(" | ").list.get(0).str.strip_chars().alias(col_codigo),
            pl.col(columna).str.split(" | ").list.get(1).str.strip_chars().alias(columna)
        ])
    
    def mapear_proveedor(self, df: pl.DataFrame, proveedores_db: dict) -> pl.DataFrame:
        return df.with_columns([
            pl.col("N. IDENTIFICACION").map_elements(
                lambda ruc: proveedores_db.get(ruc, None),
                return_dtype=pl.Utf8
            ).alias("_nombre_estandarizado"),
            pl.col("N. IDENTIFICACION").map_elements(
                lambda ruc: "Si" if ruc in proveedores_db else "No",
                return_dtype=pl.Utf8
            ).alias("MAPEADO")
        ]).with_columns([
            pl.when(pl.col("_nombre_estandarizado").is_not_null())
            .then(pl.col("_nombre_estandarizado"))
            .otherwise(pl.col("PROVEEDOR"))
            .alias("PROVEEDOR")
        ]).drop("_nombre_estandarizado")
    
    def calcular_monto(self,df:pl.DataFrame,mapeo_transaccion:dict=None)->pl.DataFrame:
        if mapeo_transaccion is None:
            mapeo_transaccion = {
                "COMPRA": "E. COSTO",
                "COMPRA-ND": "E. COSTO",
                "COMPRA-NC": "S. COSTO",
                "VENTA": "S. COSTO"
                }
        
        expr = pl.lit(None).cast(pl.Float64)
        for transaccion, col_oringen in mapeo_transaccion.items():
            expr=pl.when(pl.col("TRANSACCION")==transaccion)\
                         .then(pl.col(col_oringen).cast(pl.Float64,strict=False))\
                         .otherwise(expr)
        return df.with_columns(expr.alias("MONTO"))
    
    def calcular_monto_neto(self, df: pl.DataFrame,
                             transacciones_negativas: list = None) -> pl.DataFrame:
        """
        Deriva MONTO_NETO desde MONTO aplicando signo contable:
        - Negativo para egresos (COMPRA, COMPRA-ND, COMPRA-NC)
        - Positivo para ingresos (VENTA)
        - None si MONTO es None
        """
        if transacciones_negativas is None:
            transacciones_negativas = ["COMPRA", "COMPRA-ND", "COMPRA-NC"]
            
        return df.with_columns(
            pl.when(pl.col("MONTO").is_null())
            .then(pl.lit(None).cast(pl.Float64))
            .when(pl.col("TRANSACCION").is_in(transacciones_negativas))
            .then(pl.col("MONTO") * -1)
            .otherwise(pl.col("MONTO"))
            .alias("MONTO_NETO")
        )
    
    
    
    
    def convertir_fecha(self, df: pl.DataFrame, columna_fecha: str = "FECHA") -> pl.DataFrame:
        if df.schema[columna_fecha] == pl.Utf8:
            # Cuando el Excel llega por upload (BytesIO), calamine a veces entrega
            # la fecha como texto "YYYY-MM-DD HH:MM:SS" en vez de tipo fecha real.
            return df.with_columns([
                pl.col(columna_fecha).str.to_datetime(strict=False).cast(pl.Date).alias(columna_fecha)
            ])
        return df.with_columns([
            pl.col(columna_fecha).cast(pl.Date, strict=False).alias(columna_fecha)
        ])
    
    def agregar_mes(self, df: pl.DataFrame, columna_fecha: str = "FECHA") -> pl.DataFrame:
        return df.with_columns([
            pl.col(columna_fecha).dt.month().alias("MES"),
            pl.col(columna_fecha).dt.year().alias("ANO"),
            pl.col(columna_fecha).dt.strftime("%b-%y").str.to_lowercase().alias("MES_ANO")
        ])
    
    MAPEO_EMPRESA = {
        "HENGYANG CIA LTDA": "HENGYANG",
        "AERO WANG AERWANG C LTDA": "AEROWANG",
        "HENG XIN CIA LTDA": "HENGXIN",
        "GOLDCAMARON C LTDA": "GOLDCAMARON",
        "SOCIEDAD CIVIL DE HECHO SOLCAMARON": "SOC. SOLCAMARON",
        "SOCIEDAD CIVIL DE HECHO WALAB": "SOC. WALAB",
        "SOCIEDAD CIVIL DE HECHO MZ": "SOC. MZ",
        "LABORATORIO CAMARONERA SEA LAB S A": "LAB. SEALAB",
        "SOCIEDAD CIVIL DE HECHO WANG EJE": "SOC. WANGEJE",
        "LABORATORIO Y CAMARONERA WANBRI S A": "LAB. WANBRI",
        "XIN REN CIA LTDA": "XINREN"
    }

    def mapear_empresa(self, df: pl.DataFrame, columna: str = "EMPRESA") -> pl.DataFrame:
        return df.with_columns([
            pl.col(columna).replace(self.MAPEO_EMPRESA, default=pl.col(columna)).alias(columna)
        ])

    def separar_categoria(self, df: pl.DataFrame, columna: str = "CATEGORIA") -> pl.DataFrame:
        return df.with_columns([
            pl.col(columna).str.extract(r"\((\d+)\)\s*$", 1).alias("COD CATEGORIA"),
            pl.col(columna).str.replace(r"\s*\(\d+\)\s*$", "").str.strip_chars().alias(columna)
        ])
    
    def aplicar_categorias(self, df: pl.DataFrame, reglas: list) -> pl.DataFrame:
        df_reglas = pl.DataFrame(reglas).select([
            "empresa", "categoria", "transaccion", "producto",
            "categoria_compras", "categoria_reporte", "tipo_empresa"
        ])
        return df.join(
            df_reglas,
            left_on=["EMPRESA", "CATEGORIA", "TRANSACCION", "PRODUCTO"],
            right_on=["empresa", "categoria", "transaccion", "producto"],
            how="left"
        ).rename({
            "categoria_compras": "CATEGORIA_COMPRAS",
            "categoria_reporte": "CATEGORIA_REPORTE",
            "tipo_empresa": "TIPO_EMPRESA"
        })
    
    def limpiar_espacios(self, df: pl.DataFrame, columnas: list) -> pl.DataFrame:
        return df.with_columns([
            pl.col(c).str.strip_chars() for c in columnas if c in df.columns
        ])
    
    
    def eliminar_imb(self, df: pl.DataFrame) -> pl.DataFrame:
        return df.filter(
            ~pl.col("PRODUCTO").str.contains("IMB").fill_null(False)
       )
    
    COLUMNAS_NUMERICAS = [
        "E. CANTIDAD", "S. CANTIDAD", "SAL. CANTIDAD",
        "E. COSTO", "S. COSTO", "SAL. COSTO", "C. ACTUAL"
    ]

    def normalizar_numericas(self, df: pl.DataFrame, columnas: list = None) -> pl.DataFrame:
        columnas = columnas or self.COLUMNAS_NUMERICAS
        expresiones = []
        for col in columnas:
            if col not in df.columns:
                continue
            if df.schema[col] == pl.Utf8:
                expresiones.append(
                    pl.col(col)
                    .str.strip_chars()
                    .str.replace_all(",", "")
                    .cast(pl.Float64, strict=False)
                    .alias(col)
                )
            else:
                expresiones.append(pl.col(col).cast(pl.Float64, strict=False).alias(col))
        return df.with_columns(expresiones) if expresiones else df
    
    def aplicar_sectores(self, df: pl.DataFrame, reglas: list) -> pl.DataFrame:
        if not reglas:
            return df.with_columns(pl.lit("SIN SECTOR").alias("SECTOR"))
        df_reglas = pl.DataFrame(reglas).select(["empresa", "bodega", "sector"])
        return df.join(
            df_reglas,
            left_on=["EMPRESA", "BODEGA"],
            right_on=["empresa", "bodega"],
            how="left"
        ).with_columns(
            pl.col("sector").fill_null("SIN SECTOR").alias("SECTOR")
        ).drop("sector")
    
    
    
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
    
    
    