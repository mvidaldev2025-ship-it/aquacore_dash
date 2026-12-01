import polars as pl
import unicodedata


class EtlComprasK:

    def leer_hoja(self, ruta: str, hoja: str) -> pl.DataFrame:
        return pl.read_excel(
            source=ruta,
            sheet_name=hoja,
            has_header=False,
            engine="calamine"
        )

    def extraer_metadatos(self, df: pl.DataFrame) -> dict:
        empresa = df[0, 0]
        tipo_reporte = df[1, 0]
        f_desde = df[2, 1]
        f_hasta = df[3, 1]
        if isinstance(empresa, tuple):
            empresa = empresa[0]
        return {
            "empresa": str(empresa),
            "tipo_reporte": str(tipo_reporte),
            "f_desde": str(f_desde),
            "f_hasta": str(f_hasta)
        }

    def detectar_fila_encabezado(self, df: pl.DataFrame, texto: str = "Centro de producci") -> int:
        for i in range(len(df)):
            fila = [str(v) for v in df.row(i)]
            if any(texto in v for v in fila):
                return i
        return 5

    def eliminar_filas(self, df: pl.DataFrame, n_filas: int) -> pl.DataFrame:
        return df.slice(n_filas)

    def establecer_encabezados(self, df: pl.DataFrame) -> pl.DataFrame:
        nuevos = [str(v) if v is not None else f"COL_{i}" 
                  for i, v in enumerate(df.row(0))]
        vistos = {}
        resultado = []
        for nombre in nuevos:
            if nombre in vistos:
                vistos[nombre] += 1
                resultado.append(f"{nombre}_{vistos[nombre]}")
            else:
                vistos[nombre] = 0
                resultado.append(nombre)
        return df.slice(1).rename(dict(zip(df.columns, resultado)))

    def limpiar_encabezados(self, df: pl.DataFrame) -> pl.DataFrame:
        import unicodedata
        def limpiar(t):
            t = str(t).strip()
            t = unicodedata.normalize('NFKD', t)
            t = t.encode('ascii', 'ignore').decode('ascii')
            return t.upper()
        return df.rename({c: limpiar(c) for c in df.columns})
    
    def agregar_columnas_meta(self, df: pl.DataFrame, meta: dict) -> pl.DataFrame:
        return df.with_columns([
            pl.lit(meta["empresa"]).alias("EMPRESA"),
            pl.lit(meta["tipo_reporte"]).alias("TIPO_REPORTE"),
            pl.lit(meta["f_desde"]).alias("F_DESDE"),
            pl.lit(meta["f_hasta"]).alias("F_HASTA")
        ])
    
    
    
    
    
    
    
    
    
    
    
    
    
    