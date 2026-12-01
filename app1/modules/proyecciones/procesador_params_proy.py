# modules/gestion_datos/procesador_params_proy.py
from modules.proyecciones.etl_proyecciones import EtlProyecciones


class ProcesadorParamsProy:

    def __init__(self):
        self.etl = EtlProyecciones()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error obtener_todos: {e}")
            return []

    def obtener_por_id(self, id: int):
        try:
            return self.etl.obtener_por_id(id)
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error obtener_por_id: {e}")
            return None

    def obtener_empresas(self):
        try:
            return self.etl.obtener_empresas()
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error obtener_empresas: {e}")
            return []

    def obtener_sectores(self, empresa: str):
        try:
            return self.etl.obtener_sectores(empresa)
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error obtener_sectores: {e}")
            return []

    def guardar(self, datos: dict, id: int = None):
        try:
            if id:
                self.etl.actualizar(id, datos)
            else:
                self.etl.insertar(datos)
            return True, "Guardado correctamente"
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error guardar: {e}")
            return False, str(e)

    def borrar(self, id: int):
        try:
            self.etl.borrar(id)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorParamsProy] Error borrar: {e}")
            return False, str(e)