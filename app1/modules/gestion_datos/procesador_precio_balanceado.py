# modules/gestion_datos/procesador_precio_balanceado.py
from modules.gestion_datos.etl_db_precio_balanceado import EtlDbPrecioBalanceado


class ProcesadorPrecioBalanceado:

    def __init__(self):
        self.etl = EtlDbPrecioBalanceado()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorPrecioBalanceado] Error obtener_todos: {e}")
            return []

    def obtener_por_id(self, id: int):
        try:
            return self.etl.obtener_por_id(id)
        except Exception as e:
            print(f"[ProcesadorPrecioBalanceado] Error obtener_por_id: {e}")
            return None

    def obtener_vigente(self):
        try:
            return self.etl.obtener_vigente()
        except Exception as e:
            print(f"[ProcesadorPrecioBalanceado] Error obtener_vigente: {e}")
            return None

    def guardar(self, datos: dict, id: int = None):
        try:
            if id:
                self.etl.actualizar(id, datos)
            else:
                self.etl.insertar(datos)
            return True, "Guardado correctamente"
        except Exception as e:
            print(f"[ProcesadorPrecioBalanceado] Error guardar: {e}")
            return False, str(e)

    def borrar(self, id: int):
        try:
            self.etl.borrar(id)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorPrecioBalanceado] Error borrar: {e}")
            return False, str(e)