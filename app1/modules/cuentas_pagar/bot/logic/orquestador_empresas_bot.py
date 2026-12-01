from modules.cuentas_pagar.bot.logic.procesador_empresas_bot import ProcesadorEmpresasBot


class OrquestadorEmpresasBot:

    def __init__(self):
        self.procesador = ProcesadorEmpresasBot()

    def obtener_tabla(self):
        return self.procesador.obtener_todos()

    def obtener_para_editar(self, id: int):
        return self.procesador.obtener_por_id(id)

    def guardar(self, datos: dict, id: int = None):
        return self.procesador.guardar(datos, id)

    def borrar(self, id: int):
        return self.procesador.borrar(id)
    
    def obtener_lista_nombres(self):
        """Retorna solo los nombres para el dropdown del bot"""
        records = self.procesador.obtener_todos()
        return [r.get("nombre") for r in records if r.get("nombre")]