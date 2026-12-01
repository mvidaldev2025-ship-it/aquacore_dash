import polars as pl
from modules.compras_k.logica.etl2_compras_k import Etl2ComprasK
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.orquestador_reglas_categoria_rc import OrquestadorReglasCategoriaRc
from modules.compras_k.componentes.crud_reglas_sector.boton_guardar_bd_rs.orquestador_reglas_sector_rs import OrquestadorReglasSectorRs

class Procesador2ComprasK:

    def __init__(self, df: pl.DataFrame, proveedores_db:dict):
        self.df = df
        self.proveedores_db = proveedores_db
        self.transformador = Etl2ComprasK()
        self.orquestador_reglas = OrquestadorReglasCategoriaRc()
        self.orquestador_sectores = OrquestadorReglasSectorRs()

    def procesar(self):
        self.df = self.transformador.eliminar_nulos(self.df)
        self.df = self.transformador.eliminar_nulos(self.df)
        self.df = self.transformador.normalizar_numericas(self.df)
        print("=== DESPUES de normalizar_numericas ===")
        for col in ["E. CANTIDAD", "E. COSTO", "N. IDENTIFICACION"]:
           if col in self.df.columns:
               print(f"  {col} | dtype={self.df.schema[col]} | muestra={self.df[col].head(5).to_list()}")
        self.df = self.transformador.eliminar_imb(self.df)
        self.df = self.transformador.separar_columna(self.df, "PROVEEDOR", "COD PROVEEDOR")

        # PASO 3 - mapear proveedor desde BD
        self.df = self.transformador.mapear_proveedor(self.df, self.proveedores_db)

        # PASO 4 - calcular monto
        # self.df = self.transformador.calcular_monto(self.df)
        self.df = self.transformador.calcular_monto(self.df)
        self.df = self.transformador.calcular_monto_neto(self.df)
        
        # PASO 5 - convertir Fechas
        self.df = self.transformador.convertir_fecha(self.df)
        

        # PASO 6 - agregar mes
        self.df = self.transformador.agregar_mes(self.df)
        
        # PASO 7 - mapear empresa (nombre largo -> codigo corto)
        self.df = self.transformador.mapear_empresa(self.df)

        # PASO 8 - separar categoria (extraer codigo entre parentesis)
        self.df = self.transformador.separar_categoria(self.df)
        
        # PASO 9 - aplicar categorias (join contra BD de reglas)
        self.df = self.transformador.limpiar_espacios(
            self.df, ["EMPRESA", "CATEGORIA", "TRANSACCION", "PRODUCTO"]
        )
        # PASO 10 - limpiar espacios
        reglas = self.orquestador_reglas.obtener_todos()
        self.df = self.transformador.aplicar_categorias(self.df, reglas)
        
        # PASO 10 - limpiar espacios
        self.df = self.transformador.limpiar_espacios(
            self.df, ["EMPRESA", "CATEGORIA", "TRANSACCION", "PRODUCTO"]
        )
        
        # PASO 11 - aplicar sectores (join contra BD de reglas sector)
        reglas_sector = self.orquestador_sectores.obtener_todos()
        self.df = self.transformador.aplicar_sectores(self.df, reglas_sector)
        
        print("=== FINAL DEL PIPELINE (antes de return) ===")
        for col in ["E. CANTIDAD", "E. COSTO", "N. IDENTIFICACION", "FECHA", "TIPO_EMPRESA"]:
            if col in self.df.columns:
                print(f"  {col} | dtype={self.df.schema[col]} | muestra={self.df[col].head(5).to_list()}")
            else:
                print(f"  {col} | NO EXISTE EN EL DF")

        return self

    def get_df(self) -> pl.DataFrame:
        return self.df