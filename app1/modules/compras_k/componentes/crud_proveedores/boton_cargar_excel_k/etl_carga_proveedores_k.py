import base64
import io
import polars as pl


class EtlCargaProveedoresK:

    def decodificar(self, contents: str) -> bytes:
        _, content_string = contents.split(",")
        return base64.b64decode(content_string)

    def leer_excel(self, decoded: bytes) -> pl.DataFrame:
        return pl.read_excel(
            io.BytesIO(decoded),
            sheet_id=1,
            has_header=False,
            engine="calamine"
        )

    def establecer_encabezados(self, df: pl.DataFrame) -> pl.DataFrame:
        nuevos = [str(v).strip().lower() for v in df.row(0)]
        return df.slice(1).rename(dict(zip(df.columns, nuevos)))

    def limpiar(self, df: pl.DataFrame) -> pl.DataFrame:
        return df.select(["n_identificacion", "proveedor"]).with_columns([
            pl.col("n_identificacion").cast(pl.Utf8).str.strip_chars(),
            pl.col("proveedor").cast(pl.Utf8).str.strip_chars().str.to_uppercase()
        ]).filter(pl.col("n_identificacion").is_not_null())