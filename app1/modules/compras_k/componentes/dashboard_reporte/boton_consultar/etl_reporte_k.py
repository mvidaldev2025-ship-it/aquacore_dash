# modules/compras_k/componentes/dashboard_reporte/boton_consultar/etl_reporte_k.py
import polars as pl
from database.db import get_session
from database.models_tablas import compras_kardex
from datetime import date

class EtlReporteK:
    """Metodos atomizados para el reporte: traer datos crudos y,
    en metodos separados, ir filtrando/limpiando."""

    def obtener_todo(self) -> pl.DataFrame:
        with get_session() as session:
            r = session.execute(compras_kardex.select()).fetchall()
            registros = [dict(x._mapping) for x in r]

        if not registros:
            return pl.DataFrame()

        return pl.DataFrame(registros, infer_schema_length=None)
    
    def filtrar_fechas(self, df: pl.DataFrame, fecha_desde, fecha_hasta) -> pl.DataFrame:
        if df.is_empty():
            return df
        if isinstance(fecha_desde, str):
            fecha_desde = date.fromisoformat(fecha_desde)
        if isinstance(fecha_hasta, str):
            fecha_hasta = date.fromisoformat(fecha_hasta)
        df = df.with_columns(
            pl.col("fecha").str.to_datetime(format="%Y-%m-%dT%H:%M:%S", strict=False).cast(pl.Date)
        )
        if fecha_desde:
            df = df.filter(pl.col("fecha") >= fecha_desde)
        if fecha_hasta:
            df = df.filter(pl.col("fecha") <= fecha_hasta)
        return df
    
    def filtrar_empresas(self,df:pl.DataFrame,empresas:list[str]|None)->pl.DataFrame:
        if df.is_empty() or not empresas:
            return df
        return df.filter(pl.col("empresa").is_in(empresas))
    
    def filtrar_sectores(self, df: pl.DataFrame, sectores: list | None) -> pl.DataFrame:
        if df.is_empty() or not sectores:
            return df
        return df.filter(pl.col("sector").is_in(sectores))
    
    def eliminar_filas_por_valor(self, df: pl.DataFrame, columna: str, valor: str) -> pl.DataFrame:
        if df.is_empty():
            return df
        return df.filter(pl.col(columna) != valor)

        
    
    def seleccionar_columnas(self,df:pl.DataFrame,columnas:list[str], modo:str="mantener")->pl.DataFrame:
        if df.is_empty():
            return df
        if modo=="mantener":
            return df.select(columnas)
        elif modo=="eliminar":
            return df.drop(columnas)
        return df
    
    def limpiar_categorias(self, df: pl.DataFrame) -> pl.DataFrame:
        if df.is_empty():
            return df
        return df.with_columns([
            pl.col("monto").cast(pl.Float64, strict=False).fill_null(0.0),
            pl.col("monto_neto").cast(pl.Float64, strict=False).fill_null(0.0),
            pl.col("categoria_reporte").fill_null("SIN CLASIFICAR"),
            pl.col("categoria_compras").fill_null("SIN CATEGORIA"),
        ])
    
    def calcular_monto_neto(self, df: pl.DataFrame,
                         transacciones_negativas: list = None) -> pl.DataFrame:
        """Deriva monto_neto con signo contable desde monto y transaccion."""
        if df.is_empty():
            return df
        if transacciones_negativas is None:
            transacciones_negativas = ["COMPRA", "COMPRA-ND", "COMPRA-NC"]
        return df.with_columns(
            pl.when(pl.col("monto").is_null())
            .then(pl.lit(None).cast(pl.Float64))
            .when(pl.col("transaccion").is_in(transacciones_negativas))
            .then(pl.col("monto") * -1)
            .otherwise(pl.col("monto"))
            .alias("monto_neto")
            )
    
    def agrupar(self, df: pl.DataFrame) -> pl.DataFrame:
        if df.is_empty():
            return df
        return (
            df.group_by(["categoria_reporte", "categoria_compras", "mes_ano", "ano", "mes"])
            .agg(pl.col("monto_neto").sum())
        )

    def pivotar(self, df: pl.DataFrame) -> pl.DataFrame:
        if df.is_empty():
            return df
        periodos = (
            df.select(["ano", "mes", "mes_ano"])
            .unique()
            .sort(["ano", "mes"])["mes_ano"]
            .to_list()
        )
        pivot = df.pivot(
            on="mes_ano",
            index=["categoria_reporte", "categoria_compras"],
            values="monto_neto",
            aggregate_function="sum",
        ).fill_null(0.0)
        return pivot.select(["categoria_reporte", "categoria_compras", *periodos])
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    