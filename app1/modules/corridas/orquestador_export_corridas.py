# modules/corridas/orquestador_export_corridas.py
import pandas as pd
import os
from modules.corridas.exportador_corridas import ExportadorCorridas
from modules.corridas.procesador_reporte_corridas import ProcesadorReporteCorridas
from modules.corridas.procesador_disenio_corrida import ProcesadorDisenioCorridas
from modules.corridas.exportador_corridas import MODO_SERVIDOR


class OrquestadorExportCorridas:
    """
    Orquestador de exportacion de corridas.
    Por ahora exporta directo sin proceso intermedio.
    """
    def __init__(self):
        self.exportador = ExportadorCorridas()

    def ejecutar(self, editado_records, selected_ids, meta):
        """
        Parámetros:
        -----------
        editado_records : list
            Records del grid con ediciones
        selected_ids : list
            IDs de filas seleccionadas — si es None exporta todo
        meta : dict
            Metadata del archivo original
        """
        # 1. Construir df del grid
        try:
            df = pd.DataFrame(editado_records)
            print("1. df creado", df.dtypes)
            if selected_ids:
               selected_ids = [int(i) for i in selected_ids]
               df["__row_id"] = pd.to_numeric(df["__row_id"], errors="coerce")
               df = df[df["__row_id"].isin(selected_ids)]
            df = df.drop(columns=["__row_id", "__select__"], errors="ignore")
            print("2. df limpio", df.shape)
            
        # 2. Procesar reporte
            procesador = ProcesadorReporteCorridas(df)
            procesador.procesar()
            print("3. procesado ok")
            df_dict = procesador.get_dict()
            df_maestro = procesador.get_maestro()

        # 3. Armar diccionario export
            diccionario_export = {}
            diccionario_export["DATOS"] = df
            diccionario_export["MAESTRO"] = df_maestro
            diccionario_export.update(df_dict)

        # 4. Exportar
            ruta = self.exportador.exportar(diccionario_export)
        
        # 5. Aplicar disenio al archivo en disco
            ProcesadorDisenioCorridas(ruta).procesar()
            print("5. diseño aplicado")
        
        # 6. Aplicar diseño
            
            if MODO_SERVIDOR:
                # Leer bytes del archivo ya con diseño y retornar para descarga
                with open(ruta, "rb") as f:
                    bytes_archivo = f.read()
                return {"bytes": bytes_archivo, "nombre": os.path.basename(ruta)}
            else:
                os.startfile(ruta)
                return ruta
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            