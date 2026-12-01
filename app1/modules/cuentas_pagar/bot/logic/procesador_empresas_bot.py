from modules.cuentas_pagar.bot.logic.etl_empresas_bot import EtlEmpresasBot


class ProcesadorEmpresasBot:

    def __init__(self):
        self.etl = EtlEmpresasBot()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorEmpresasBot] Error obtener_todos: {e}")
            return []

    def obtener_por_id(self, id: int):
        try:
            return self.etl.obtener_por_id(id)
        except Exception as e:
            print(f"[ProcesadorEmpresasBot] Error obtener_por_id: {e}")
            return None

    def guardar(self, datos: dict, id: int = None):
        try:
            if id:
                self.etl.actualizar(id, datos)
            else:
                self.etl.insertar(datos)
            return True, "Guardado correctamente"
        except Exception as e:
            print(f"[ProcesadorEmpresasBot] Error guardar: {e}")
            return False, str(e)

    def borrar(self, id: int):
        try:
            self.etl.borrar(id)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorEmpresasBot] Error borrar: {e}")
            return False, str(e)