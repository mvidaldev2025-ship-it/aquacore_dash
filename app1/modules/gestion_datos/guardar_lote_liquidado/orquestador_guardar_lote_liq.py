# modules/gestion_datos/guardar_lote_liquidado/orquestador_guardar_lote_liq.py
from dash import html
from modules.gestion_datos.guardar_lote_liquidado.procesador_guardar_lote_liq import ProcesadorGuardarLoteLiq


class OrquestadorGuardarLoteLiq:

    def verificar(self, store_data):
        procesador = ProcesadorGuardarLoteLiq(store_data)
        nuevos, duplicados = procesador.verificar()
        resumen = html.Div([
            html.P(f"Total registros a guardar: {nuevos + duplicados}",
                   className="fw-bold"),
            html.P(f"Registros nuevos: {nuevos}",
                   style={"color": "green"}),
            html.P(f"Registros duplicados (se sobreescribirán): {duplicados}",
                   style={"color": "orange"}) if duplicados > 0 else
            html.P("Sin duplicados", style={"color": "green"}),
        ])
        return resumen, nuevos, duplicados

    def guardar(self, store_data):
        procesador = ProcesadorGuardarLoteLiq(store_data)
        insertados, actualizados, errores = procesador.guardar()
        return (f"✓ Insertados: {insertados} | "
                f"Actualizados: {actualizados} | "
                f"Errores: {errores}")