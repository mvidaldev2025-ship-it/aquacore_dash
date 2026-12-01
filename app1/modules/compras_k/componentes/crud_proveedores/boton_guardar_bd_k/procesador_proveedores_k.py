from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.etl_db_proveedores_k import EtlDbProveedoresK


class ProcesadorProveedoresK:

    def __init__(self):
        self.etl = EtlDbProveedoresK()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorProveedoresK] Error obtener_todos: {e}")
            return []

    def obtener_por_ruc(self, ruc: str):
        try:
            return self.etl.obtener_por_ruc(ruc)
        except Exception as e:
            print(f"[ProcesadorProveedoresK] Error obtener_por_ruc: {e}")
            return None

    def guardar(self, datos: list) -> str:
        try:
            # Deduplicar por RUC — quedarse con el ultimo
            datos_unicos = {}
            for row in datos:
                ruc = str(row.get("n_identificacion", "")).strip()
                nombre = str(row.get("nombre") or row.get("proveedor", "")).strip().upper()
                if ruc and nombre and ruc != "None" and nombre != "None":
                    datos_unicos[ruc] = nombre

            existentes = {r["n_identificacion"]: r["id"] 
                          for r in self.etl.obtener_todos()}
        
            nuevos = []
            actualizados = errores = 0
        
            for ruc, nombre in datos_unicos.items():
                d = {"n_identificacion": ruc, "nombre": nombre, "activo": 1}
                if ruc in existentes:
                    self.etl.actualizar(existentes[ruc], d)
                    actualizados += 1
                else:
                    nuevos.append(d)

            if nuevos:
                self.etl.insertar_masivo(nuevos)
        
            return f"Insertados: {len(nuevos)} | Actualizados: {actualizados} | Errores: {errores}"
        except Exception as e:
            print(f"[ProcesadorProveedoresK] Error guardar: {e}")
            return f"Error: {str(e)}"