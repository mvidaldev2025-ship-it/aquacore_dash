# modules/compras_k/componentes/crud_reglas_sector/boton_cargar_excel_rs/etl_carga_reglas_rs.py
import base64
import io
import polars as pl


class EtlCargaReglasRs:

    def decodificar(self, contents: str) -> bytes:
        _, content_string = contents.split(",")
        return base64.b64decode(content_string)

    def leer_excel(self, decoded: bytes) -> pl.DataFrame:
        return pl.read_excel(io.BytesIO(decoded), sheet_id=1, engine="calamine")

    def limpiar(self, df: pl.DataFrame) -> pl.DataFrame:
        df = df.rename({c: c.strip().lower().replace(" ", "_") for c in df.columns})
        cols = ["empresa", "bodega", "sector", "activo"]
        cols_presentes = [c for c in cols if c in df.columns]
        df = df.select(cols_presentes)
        df = df.with_columns([
            pl.col(c).cast(pl.Utf8).str.strip_chars().str.to_uppercase()
            for c in cols_presentes if c != "activo"
        ])
        if "activo" in df.columns:
            df = df.with_columns([
                pl.col("activo").cast(pl.Int64, strict=False).fill_null(1)
            ])
        return df.filter(
            pl.col("empresa").is_not_null() &
            pl.col("bodega").is_not_null() &
            pl.col("sector").is_not_null()
        )