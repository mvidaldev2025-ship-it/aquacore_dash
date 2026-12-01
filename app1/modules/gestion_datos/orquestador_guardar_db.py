# modules/gestion_datos/orquestador_guardar_db.py
import pandas as pd
from dash import html
from modules.gestion_datos.procesador_guardar_db import ProcesadorGuardarDb


class OrquestadorGuardarDb:

    def verificar(self, store_data):
        """
        Verifica cuantos registros son nuevos y duplicados.
        Devuelve el resumen para mostrar en el modal.
        """
        procesador = ProcesadorGuardarDb(store_data)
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
        """
        Guarda los datos en la base de datos.
        Devuelve mensaje de resultado.
        """
        procesador = ProcesadorGuardarDb(store_data)
        insertados, actualizados, errores = procesador.guardar()

        return (f"✓ Insertados: {insertados} | "
                f"Actualizados: {actualizados} | "
                f"Errores: {errores}")