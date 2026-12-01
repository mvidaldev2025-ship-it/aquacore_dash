from core.cargador_reporte_costo import CargadorArchivoCosto
from modules.gestion_datos.procesador_carga_semanal import ProcesadorCostos








cargador_costos = CargadorArchivoCosto(
    ruta=r"F:\Control de Pesos-Costos\AÑO 2026\HENG XIN\HX-3\Formato Control de Costos\AÑO 2026\04 ABRIL 2026\HX3-Resumen Costos-21 ABRIL 2026.xlsx",
    solo_visibles=True,
    primera_hoja=False
)

datos_crudos = cargador_costos.cargar()

procesador = ProcesadorCostos(datos_crudos)
df_final=procesador.procesador()

df_final = procesador.consolidar()