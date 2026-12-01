# modules/gestion_datos/procesador_estandares.py
from modules.gestion_datos.etl_db_estandares import EtlDbEstandares


class ProcesadorEstandares:

    def __init__(self, empresa=None, sector=None):
        self.empresa = empresa
        self.sector = sector
        self.etl = EtlDbEstandares()
        self.df = None
        self.empresas = []
        self.sectores = []

    def procesar(self):
        self.empresas = self.etl.obtener_empresas()
        if self.empresa:
            self.sectores = self.etl.obtener_sectores(self.empresa)
        if self.empresa and self.sector:
            self.df = self.etl.obtener_todos(self.empresa, self.sector)
        return self

    def insertar(self, empresa, sector, item, direccion, valor, fecha_vigencia):
        self.etl.insertar(empresa, sector, item, direccion, valor, fecha_vigencia)

    def actualizar(self, id_registro, empresa, sector, item, direccion, valor, fecha_vigencia):
        self.etl.actualizar(id_registro, empresa, sector, item, direccion, valor, fecha_vigencia)

    def eliminar(self, id_registro):
        self.etl.eliminar(id_registro)