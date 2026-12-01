# modules/gestion_datos/procesador_guardar_db.py
import pandas as pd
from sqlalchemy import text
from database.db import get_session, engine
from database.models_tablas import costos_semanales


class ProcesadorGuardarDb:

    def __init__(self, store_data):
        self.df = pd.DataFrame(store_data)
        self.df = self.df.drop(columns=["__row_id"], errors="ignore")
        self.session = get_session()

    CLAVE = ["EMPRESA", "CENTRO DE PRODUCCION", "CENTRO DE COSTO", "CORRIDA", "FECHA CORTE"]

    def _limpiar_key(self, col):
        return col.replace(" ", "_").replace("(", "").replace(")", "").replace("|", "_").replace(".", "_").replace("-", "_")

    def verificar(self):
        nuevos = 0
        duplicados = 0
        for _, row in self.df.iterrows():
            existe = self._buscar(row)
            if existe:
                duplicados += 1
            else:
                nuevos += 1
        return nuevos, duplicados

    def guardar(self):
        insertados = 0
        actualizados = 0
        errores = 0

        try:
            # Agregar ESTADO antes de filtrar
            self.df["ESTADO"] = self.df["OBSERVACIONES"].apply(
                lambda x: "LIQUIDADO" if str(x).upper() == "PESCA" else "ACTIVO"
            )

            # Filtrar columnas que existen en la tabla
            cols_tabla = [c.name for c in costos_semanales.columns
                         if c.name not in ('id', 'fecha_carga')]
            cols_df = [c for c in self.df.columns if c in cols_tabla]
            df_insertar = self.df[cols_df].copy()

            for _, row in df_insertar.iterrows():
                try:
                    existe = self._buscar(row)

                    if existe:
                        # Borrar el existente
                        self.session.execute(
                            text('DELETE FROM costos_semanales WHERE id = :_id'),
                            {"_id": existe}
                            )
                        self.session.commit()
                        #insertar el nuevo
                        df_fila = pd.DataFrame([row])
                        df_fila = df_fila.drop(columns=["id", "fecha_carga"], errors="ignore")
                        df_fila.to_sql(
                            'costos_semanales',
                            con=engine,
                            if_exists='append',
                            index=False,
                            method='multi')
                        actualizados +=1
                        
                    else:

                        # INSERT
                        df_fila = pd.DataFrame([row])
                        df_fila = df_fila.drop(columns=["id", "fecha_carga"], errors="ignore")
                        df_fila.to_sql(
                            'costos_semanales',
                            con=engine,
                            if_exists='append',
                            index=False,
                            method='multi'
                        )
                        insertados += 1

                except Exception as e:
                    print(f"[ERROR fila]: {str(e)}")
                    errores += 1
                    continue

            self.session.commit()

        except Exception as e:
            self.session.rollback()
            raise e
        finally:
            self.session.close()

        return insertados, actualizados, errores

    def _buscar(self, row):
        filtros = " AND ".join([
            f'"{col}" = :{self._limpiar_key(col)}'
            for col in self.CLAVE
        ])
        params = {
            self._limpiar_key(col): row.get(col)
            for col in self.CLAVE
        }
        print(f"[_buscar] params: {params}")
        stmt = text(f'SELECT id FROM costos_semanales WHERE {filtros}')
        resultado = self.session.execute(stmt, params).fetchone()
        print(f"[_buscar] resultado: {resultado}")
        return resultado[0] if resultado else None