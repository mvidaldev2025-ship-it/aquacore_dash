# modules/compras_k/componentes/crud_reglas_categoria/boton_cargar_excel_rc/etl_carga_reglas_rc.py
import base64
import io
import polars as pl


class EtlCargaReglasRc:

    def decodificar(self, contents: str) -> bytes:
        _, content_string = contents.split(",")
        return base64.b64decode(content_string)

    def leer_excel(self, decoded: bytes) -> pl.DataFrame:
        return pl.read_excel(io.BytesIO(decoded), sheet_id=1, engine="calamine")

    def limpiar(self, df: pl.DataFrame) -> pl.DataFrame:
        df = df.rename({c: c.strip().lower().replace(" ", "_") for c in df.columns})
        cols = ["empresa", "categoria", "transaccion", "producto", "categoria_compras", "categoria_reporte"]
        cols_presentes = [c for c in cols if c in df.columns]
        df = df.select(cols_presentes)
        df = df.with_columns([
            pl.col(c).cast(pl.Utf8).str.strip_chars().str.to_uppercase() for c in cols_presentes
        ])
        return df.filter(
            pl.col("empresa").is_not_null() & pl.col("producto").is_not_null()
        )