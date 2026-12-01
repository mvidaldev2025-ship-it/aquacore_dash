# modules/compras_k/componentes/crud_reglas_categoria/boton_guardar_bd_rc/procesador_reglas_categoria_rc.py
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.etl_db_reglas_categoria_rc import EtlDbReglasCategoriaRc


class ProcesadorReglasCategoriaRc:

    def __init__(self):
        self.etl = EtlDbReglasCategoriaRc()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error obtener_todos: {e}")
            return []

    def guardar_una(self, id, datos: dict) -> str:
        try:
            datos_limpios = {
                "empresa": str(datos.get("empresa", "")).strip().upper(),
                "categoria": str(datos.get("categoria", "")).strip().upper(),
                "transaccion": str(datos.get("transaccion", "")).strip().upper(),
                "producto": str(datos.get("producto", "")).strip().upper(),
                "categoria_compras": str(datos.get("categoria_compras", "")).strip().upper(),
                "categoria_reporte": str(datos.get("categoria_reporte", "")).strip().upper(),
                "tipo_empresa": str(datos.get("tipo_empresa", "")).strip().upper(),
                "activo": int(datos.get("activo", 1)),
            }
            if not datos_limpios["empresa"] or not datos_limpios["producto"]:
                return "Error: Empresa y Producto son obligatorios."

            if id:
                self.etl.actualizar(id, datos_limpios)
                return "Regla actualizada correctamente."
            else:
                self.etl.insertar(datos_limpios)
                return "Regla creada correctamente."
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error guardar_una: {e}")
            return f"Error: {str(e)}"

    def eliminar(self, ids: list) -> str:
        try:
            if not ids:
                return "No hay registros seleccionados."
            self.etl.eliminar(ids)
            return f"{len(ids)} regla(s) eliminada(s)."
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error eliminar: {e}")
            return f"Error: {str(e)}"

    def guardar_masivo(self, datos: list) -> str:
        try:
            datos_limpios = []
            for row in datos:
                d = {
                    "empresa": str(row.get("empresa", "")).strip().upper(),
                    "categoria": str(row.get("categoria", "")).strip().upper(),
                    "transaccion": str(row.get("transaccion", "")).strip().upper(),
                    "producto": str(row.get("producto", "")).strip().upper(),
                    "tipo_empresa": str(row.get("tipo_empresa", "")).strip().upper(),
                    "categoria_compras": str(row.get("categoria_compras", "")).strip().upper(),
                    "categoria_reporte": str(row.get("categoria_reporte", "")).strip().upper(),
                }
                if d["empresa"] and d["producto"]:
                    datos_limpios.append(d)

            if not datos_limpios:
                return "No hay datos validos para insertar."

            existentes = {
                (r["empresa"], r["categoria"], r["transaccion"], r["producto"]): r["id"]
                for r in self.etl.obtener_todos()
            }

            nuevos = []
            actualizados = 0
            for d in datos_limpios:
                clave = (d["empresa"], d["categoria"], d["transaccion"], d["producto"])
                if clave in existentes:
                    self.etl.actualizar(existentes[clave], d)
                    actualizados += 1
                else:
                    d["activo"] = 1
                    nuevos.append(d)

            if nuevos:
                self.etl.insertar_masivo(nuevos)

            return f"Insertados: {len(nuevos)} | Actualizados: {actualizados}"
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error guardar_masivo: {e}")
            return f"Error: {str(e)}"
        
    def obtener_empresas_unicas(self):
        try:
            return self.etl.obtener_empresas_unicas()
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error obtener_empresas_unicas: {e}")
            return []
        
    def actualizar_tipo_empresa(self, empresa: str, tipo_empresa: str) -> str:
        try:
            self.etl.actualizar_tipo_por_empresa(empresa, tipo_empresa)
            return f"Tipo actualizado para {empresa}."
        except Exception as e:
            print(f"[ProcesadorReglasCategoriaRc] Error actualizar_tipo_empresa: {e}")
            return f"Error: {str(e)}"