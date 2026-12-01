# modules/control_costos/etl_reporte_costos.py
import pandas as pd
from sqlalchemy import text
from database.db import get_session


class EtlReporteCostos:

    def obtener_empresas(self):
        session = get_session()
        try:
            resultado = session.execute(
                text('SELECT DISTINCT "EMPRESA" FROM costos_semanales ORDER BY "EMPRESA"')
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_sectores(self, empresa):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "CENTRO DE PRODUCCION"
                        FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        ORDER BY "CENTRO DE PRODUCCION"'''),
                {"empresa": empresa}
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_fechas_corte(self, empresa, sector):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "FECHA CORTE"
                        FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        ORDER BY "FECHA CORTE" DESC'''),
                {"empresa": empresa, "sector": sector}
            ).fetchall()
            return [str(r[0])[:10] for r in resultado if r[0]]
        finally:
            session.close()

    def consultar_registros(self, empresa, sector, fecha_corte):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT * FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        AND "FECHA CORTE" LIKE :fecha_corte || '%'
                        ORDER BY "CORRIDA",
                                 CASE WHEN "CENTRO DE COSTO" = 'Total Lote' THEN 1 ELSE 0 END,
                                 "id"'''),#"FECHA SIEMBRA"
                {"empresa": empresa, "sector": sector, "fecha_corte": fecha_corte}
            ).fetchall()
            if resultado:
                cols = session.execute(
                    text('PRAGMA table_info(costos_semanales)')
                ).fetchall()
                nombres = [c[1] for c in cols]
                return pd.DataFrame(resultado, columns=nombres)
            return pd.DataFrame()
        finally:
            session.close()

    def dividir_por_corrida(self, df):
        """
        Divide el df en diccionario por corrida.
        Agrega 'C' al inicio para estandarizar con nombre de hojas Excel.
        """
        diccionario = {}
        for corrida, df_corrida in df.groupby("CORRIDA", sort=False):
            nombre = f"C{corrida}" if not str(corrida).startswith("C") else corrida
            diccionario[nombre] = df_corrida.reset_index(drop=True)
        return diccionario

    def transponer_corrida(self, df):
        """
        Transpone un df de corrida.
        Filas=campos, columnas=piscinas.
        """
        import datetime
        df = df.copy()
        df = df.astype(object)
        # Quitar solo columnas internas
        df = df.drop(columns=["id", "fecha_carga", "ESTADO",
                                  ], errors="ignore")
        # ORDENAR PRIMERO antes de formatear
        df["_orden"] = df["CENTRO DE COSTO"].apply(lambda x: 1 if x == "Total Lote" else 0)
        #df = df.sort_values(by=["FECHA DESDE", "_orden"], ascending=[True, True])
        df = df.sort_values(by=["_orden"], ascending=[True], kind="stable")
        df = df.drop(columns=["_orden"])
        df = df.reset_index(drop=True)
        

        # Columnas de texto — no tocar
        cols_texto = ["CENTRO DE COSTO", "EMPRESA", "CENTRO DE PRODUCCION",
                      "CORRIDA", "AGUAJE", "OBSERVACIONES", "CORRIDA ORIGEN",
                      "LABORATORIO", "NAUPLIO","CODIGO LARVA"]
        
        # Formatear fechas antes de transponer
        cols_fecha = ["FECHA PESCA", "FECHA DESDE", "FECHA SIEMBRA", "FECHA CORTE"]
        for col in cols_fecha:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%d/%m/%Y")
                df[col] = df[col].fillna("")
                
        # Calcular Mortalidad Diaria PRIMERO
        col_sob_trans_num = pd.to_numeric(df["SOBREVIVENCIA (TRANSFERIDA)"], errors="coerce")
        dias_num = pd.to_numeric(df["DIAS SECOS"], errors="coerce").replace(0, 1)
        df["MORTALIDAD DIARIA"] = (1 - col_sob_trans_num) / dias_num
                
        # Formatear porcentajes
        col_sob_lote = "SOBREVIVENCIA (LOTE)|LV COSECHA"
        if col_sob_lote in df.columns:
            total_lote_mask = df["CENTRO DE COSTO"] == "Total Lote"
            df.loc[total_lote_mask, col_sob_lote] = pd.to_numeric(
                df.loc[total_lote_mask, col_sob_lote], errors="coerce"
            ).apply(lambda x: f"{x*100:.2f}%" if pd.notna(x) else "")
            df.loc[~total_lote_mask, col_sob_lote] = pd.to_numeric(
                   df.loc[~total_lote_mask, col_sob_lote], errors="coerce"
               ).apply(lambda x: f"{x:,.2f}" if pd.notna(x) else "")
            
        # Sobrevivencia transferida — % para todos
        for col_pct in ["SOBREVIVENCIA (TRANSFERIDA)", "MORTALIDAD DIARIA"]:
            if col_pct in df.columns:
                df[col_pct] = pd.to_numeric(df[col_pct], errors="coerce")
                df[col_pct] = df[col_pct].apply(
                    lambda x: f"{x*100:.2f}%" if pd.notna(x) else ""
                    )

        
        # Formatear números — 2 decimales, nan vacío
        for col in df.columns:
            if col not in cols_texto + cols_fecha + [col_sob_lote, "SOBREVIVENCIA (TRANSFERIDA)", "MORTALIDAD DIARIA"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")
                df[col] = df[col].apply(
                    lambda x: f"{x:,.2f}" if pd.notna(x) else ""
    
                )
        # Reemplazar nan restantes
        df = df.fillna("")
        # Manejar duplicados en CENTRO DE COSTO
        conteo = {}
        nuevos_nombres = []
        for nombre in df["CENTRO DE COSTO"]:
            if nombre in conteo:
                conteo[nombre] += 1
                nuevos_nombres.append(f"{nombre}_{conteo[nombre]}")
            else:
                conteo[nombre] = 0
                nuevos_nombres.append(nombre)
        df["CENTRO DE COSTO"] = nuevos_nombres
        
        
        
        # Duplicar CENTRO DE COSTO para que quede como fila Y como encabezado
        df_con_header = df.copy()
        df_con_header.insert(0, "_header", df["CENTRO DE COSTO"])
        df_con_header = df_con_header.set_index("_header")
        df_con_header = df_con_header.T.reset_index()
        df_con_header = df_con_header.rename(columns={"index": "ITEM"})
        
        # Reordenar columnas: ITEM primero, Total Lote ultimo
        cols = list(df_con_header.columns)
        cols.remove("ITEM")
        if "Total Lote" in cols:
            cols.remove("Total Lote")
            cols = ["ITEM"] + cols + ["Total Lote"]
        else:
            cols = ["ITEM"] + cols
        df_con_header = df_con_header[cols]
        return df_con_header
