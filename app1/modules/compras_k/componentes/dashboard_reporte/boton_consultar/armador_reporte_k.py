# modules/compras_k/componentes/dashboard_reporte/boton_consultar/armador_reporte_k.py
import polars as pl
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.config_reporte_k import (
    PLANTILLA_REPORTE, OPERACIONES_A_REALIZAR, GRUPO_SIN_CLASIFICAR,FILAS_CANTIDAD
)


class ArmadorReporteK:

    def __init__(self, df_pivot: pl.DataFrame):
        self.df = df_pivot
        self.periodos = [c for c in df_pivot.columns
                         if c not in ("categoria_reporte", "categoria_compras")]
    
    def _fila_cantidad(self, nombre: str) -> dict:
       return {
           "categoria": nombre,
           "tipo_fila": "detalle",
           **{p: None for p in self.periodos},
           "total_anual": None,
           "promedio_mensual": None,
       }



    def armar(self) -> pl.DataFrame:
        filas = []
        filas_por_nombre = {}

        for bloque in PLANTILLA_REPORTE:
            if bloque["tipo"]=="grupo_cantidad":
                filas.append(self._fila_header(bloque["nombre"]))
                for nombre in FILAS_CANTIDAD:
                    filas.append(self._fila_cantidad(nombre))

            elif bloque["tipo"] == "separador":
                filas.append(self._fila_separador(bloque["nombre"]))

            elif bloque["tipo"] == "grupo":
                cat = bloque["categoria_reporte"]
                categorias = self._categorias_del_grupo(cat)
                if not categorias and bloque.get("opcional"):
                    continue
                filas.append(self._fila_header(cat))
                detalle = [self._fila_detalle(cat, c) for c in categorias]
                filas.extend(detalle)
                total = self._fila_total(cat, detalle)
                filas.append(total)
                filas_por_nombre[f"TOTAL {cat}"] = total

            elif bloque["tipo"] == "calculada":
                nombre = bloque["nombre"]
                fila = self._fila_calculada(nombre, filas_por_nombre)
                filas.append(fila)
                filas_por_nombre[nombre] = fila

        tabla = pl.DataFrame(filas, infer_schema_length=None)
        
        return tabla.with_columns([
            pl.when(pl.col("tipo_fila").is_in(["detalle", "total_grupo", "calculada"]))
                 .then(pl.sum_horizontal([pl.col(p).fill_null(0.0) for p in self.periodos]).round(2))
                 .otherwise(None)
                 .alias("total_anual"),
            pl.when(pl.col("tipo_fila").is_in(["detalle", "total_grupo", "calculada"]))
                 .then(pl.mean_horizontal([pl.col(p).fill_null(0.0) for p in self.periodos]).round(2))
                 .otherwise(None)
                 .alias("promedio_mensual"),
        ])

    def _categorias_del_grupo(self, categoria_reporte):
        return sorted(
            self.df.filter(pl.col("categoria_reporte") == categoria_reporte)
            ["categoria_compras"].unique().to_list()
        )

    def _valores(self, categoria_reporte, categoria_compras):
        fila = self.df.filter(
            (pl.col("categoria_reporte") == categoria_reporte) &
            (pl.col("categoria_compras") == categoria_compras)
        )
        if fila.is_empty():
            return {p: 0.0 for p in self.periodos}
        row = fila.row(0, named=True)
        return {p: float(row.get(p) or 0.0) for p in self.periodos}

    def _fila_separador(self, nombre):
        tipo = "separador_titulo" if nombre else "separador"
        return {"categoria": nombre, "tipo_fila": tipo,
                **{p: None for p in self.periodos}}

    def _fila_header(self, categoria_reporte):
        return {"categoria": categoria_reporte, "tipo_fila": "header_grupo",
                **{p: None for p in self.periodos}}

    def _fila_detalle(self, categoria_reporte, categoria_compras):
        return {
            "categoria": categoria_compras,
            #"categoria_reporte": categoria_reporte,
            "tipo_fila": "detalle",
            **self._valores(categoria_reporte, categoria_compras)
                }

    def _fila_total(self, categoria_reporte, detalle):
        valores = {p: sum(f[p] or 0 for f in detalle) for p in self.periodos}
        return {"categoria": f"TOTAL {categoria_reporte}", "tipo_fila": "total_grupo", **valores}
        
        
    def _fila_calculada(self, nombre, filas_por_nombre):
        valores = {p: 0.0 for p in self.periodos}
        for termino in OPERACIONES_A_REALIZAR[nombre]:
            ref = filas_por_nombre[termino["nombre"]]
            signo = 1 if termino["operador"] == "+" else -1
            for p in self.periodos:
                valores[p] += signo * (ref[p] or 0.0)
        return {"categoria": nombre, "tipo_fila": "calculada", **valores}
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    