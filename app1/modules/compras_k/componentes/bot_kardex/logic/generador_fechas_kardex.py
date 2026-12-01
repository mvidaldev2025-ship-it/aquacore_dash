# modules/compras_k/componentes/bot_kardex/logic/generador_fechas_kardex.py
import calendar
from datetime import date


def generar_rangos_kardex(fecha_desde: str, fecha_hasta: str) -> list:
    """
    Recibe fecha_desde y fecha_hasta en formato yyyy-mm-dd
    Retorna lista de tuplas (desde, hasta) en formato dd-mm-yyyy
    por cada mes del rango.

    Ejemplo:
    desde=2026-01-01, hasta=2026-03-15
    → [
        ('01-01-2026', '31-01-2026'),
        ('01-02-2026', '28-02-2026'),
        ('01-03-2026', '15-03-2026'),
      ]
    """
    d_desde = date.fromisoformat(fecha_desde)
    d_hasta = date.fromisoformat(fecha_hasta)

    rangos = []
    anio = d_desde.year
    mes  = d_desde.month

    while (anio, mes) <= (d_hasta.year, d_hasta.month):
        ultimo_dia = calendar.monthrange(anio, mes)[1]

        primer_dia = date(anio, mes, 1)
        if anio == d_desde.year and mes == d_desde.month:
            primer_dia = d_desde

        if anio == d_hasta.year and mes == d_hasta.month:
            ultimo = d_hasta.day
        else:
            ultimo = ultimo_dia

        desde_str = f"{primer_dia.day:02d}-{mes:02d}-{anio}"
        hasta_str  = f"{ultimo:02d}-{mes:02d}-{anio}"

        rangos.append((desde_str, hasta_str))

        mes += 1
        if mes > 12:
            mes = 1
            anio += 1

    return rangos