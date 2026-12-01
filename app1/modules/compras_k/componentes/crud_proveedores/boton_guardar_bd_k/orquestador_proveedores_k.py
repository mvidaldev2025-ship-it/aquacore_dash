from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.procesador_proveedores_k import ProcesadorProveedoresK


class OrquestadorProveedoresK:

    def __init__(self):
        self.procesador = ProcesadorProveedoresK()

    def obtener_todos(self):
        return self.procesador.obtener_todos()

    def guardar(self, datos: list) -> str:
        return self.procesador.guardar(datos)