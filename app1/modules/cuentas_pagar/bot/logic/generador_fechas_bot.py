# modules/finanzas/cuentas_pagar/bot/generador_fechas_bot.py
import calendar
from datetime import date


def generar_fechas(fecha_desde: str, fecha_hasta: str) -> list:
    """
    Recibe fecha_desde y fecha_hasta en formato yyyy-mm-dd (del date picker)
    Retorna lista de strings con el ultimo dia de cada mes: dd-mm-yyyy
    El ultimo elemento usa la fecha_hasta exacta si no es fin de mes.

    Ejemplo:
    desde=2026-01-01, hasta=2026-05-17
    → ['31-01-2026', '28-02-2026', '31-03-2026', '30-04-2026', '17-05-2026']
    """
    d_desde = date.fromisoformat(fecha_desde)
    d_hasta = date.fromisoformat(fecha_hasta)

    fechas = []
    anio = d_desde.year
    mes  = d_desde.month

    while (anio, mes) <= (d_hasta.year, d_hasta.month):
        ultimo_dia = calendar.monthrange(anio, mes)[1]

        if anio == d_hasta.year and mes == d_hasta.month:
            dia = d_hasta.day
        else:
            dia = ultimo_dia

        fechas.append(f"{dia:02d}-{mes:02d}-{anio}")

        mes += 1
        if mes > 12:
            mes = 1
            anio += 1

    return fechas