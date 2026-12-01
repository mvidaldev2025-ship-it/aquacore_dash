# modules/control_costos/etl_proporcion.py
from modules.control_costos.diccionarios_costos import estructura_proporcion


class EtlProporcion:

    def obtener_costo_total(self, registro):
        try:
            return float(registro.get("COSTO TOTAL") or 0)
        except:
            return 0

    def obtener_costo_libra(self, registro):
        try:
            return float(registro.get("COSTO LIBRA") or 0)
        except:
            return 0

    def obtener_valor_item(self, registro, col):
        try:
            return float(registro.get(col) or 0)
        except:
            return 0

    def calcular_proporcion(self, valor, costo_total):
        if costo_total == 0:
            return 0
        return valor / costo_total * 100

    def calcular_usd_lb(self, proporcion, costo_libra):
        return proporcion / 100 * costo_libra

    def construir_filas(self, registro):
        costo_total = self.obtener_costo_total(registro)
        costo_libra = self.obtener_costo_libra(registro)
        hectareas = self.obtener_hectareas(registro)
        dias = self.obtener_dias(registro)
        filas = []
        for item in estructura_proporcion:
            valor = self.obtener_valor_item(registro, item["col"])
            proporcion = self.calcular_proporcion(valor, costo_total)
            usd_lb = self.calcular_usd_lb(proporcion, costo_libra)
            ha_dia = self.calcular_ha_dia(valor, hectareas, dias)
            filas.append({
                "item": item["item"],
                "tipo": item["tipo"],
                "valor": valor,
                "proporcion": proporcion,
                "usd_lb": usd_lb,
                "ha_dia": ha_dia,
            })
        return filas
    
    def obtener_hectareas(self, registro):
        try:
            return float(registro.get("HECTAREAJE") or 0)
        except:
            return 0
        
    def obtener_dias(self, registro):
        try:
            return float(registro.get("EDAD (EN PISCINA)") or 0)
        except:
            return 0
        
    def calcular_ha_dia(self, valor, hectareas, dias):
        if hectareas == 0 or dias == 0:
            return 0
        return valor / (hectareas * dias)
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    