# modules/compras_k/componentes/crud_reglas_sector/boton_guardar_bd_rs/procesador_reglas_sector.py
from modules.compras_k.componentes.crud_reglas_sector.boton_guardar_bd_rs.etl_db_reglas_sector import EtlDbReglasSector


class ProcesadorReglasSector:

    def __init__(self):
        self.etl = EtlDbReglasSector()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorReglasSector] Error obtener_todos: {e}")
            return []

    def obtener_por_id(self, id: int):
        try:
            return self.etl.obtener_por_id(id)
        except Exception as e:
            print(f"[ProcesadorReglasSector] Error obtener_por_id: {e}")
            return None

    def obtener_empresas_unicas(self):
        try:
            return self.etl.obtener_empresas_unicas()
        except Exception as e:
            print(f"[ProcesadorReglasSector] Error obtener_empresas_unicas: {e}")
            return []

    def guardar(self, datos: list) -> str:
        try:
            existentes = {
                (r["empresa"], r["bodega"]): r["id"]
                for r in self.etl.obtener_todos()
            }
            nuevos = []
            actualizados = 0

            for row in datos:
                empresa = str(row.get("empresa", "")).strip().upper()
                bodega  = str(row.get("bodega",  "")).strip().upper()
                sector  = str(row.get("sector",  "")).strip().upper()
                activo  = int(row.get("activo", 1))

                if not empresa or not bodega or not sector:
                    continue

                d = {"empresa": empresa, "bodega": bodega,
                     "sector": sector, "activo": activo}
                clave = (empresa, bodega)

                if clave in existentes:
                    self.etl.actualizar(existentes[clave], d)
                    actualizados += 1
                else:
                    nuevos.append(d)

            if nuevos:
                self.etl.insertar_masivo(nuevos)

            return f"Insertados: {len(nuevos)} | Actualizados: {actualizados}"

        except Exception as e:
            print(f"[ProcesadorReglasSector] Error guardar: {e}")
            return f"Error: {str(e)}"

    def borrar(self, id: int):
        try:
            self.etl.borrar(id)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorReglasSector] Error borrar: {e}")
            return False, str(e)