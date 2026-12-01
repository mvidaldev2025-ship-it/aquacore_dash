# modules/proyecciones/modelos_proyecciones.py
import numpy as np
from scipy import stats

DISTRIBUCIONES = {
    "normal":    stats.norm,
    "beta":      stats.beta,
    "gamma":     stats.gamma,
    "lognormal": stats.lognorm
}


class ModelosProyecciones:

    # ─── MODELO GRAMOS ──────────────────────────────────────────────

    def estimar_gr_dia(self, records: list) -> dict:
        try:
            if not records or len(records) < 3:
                return None
            dias   = np.array([float(r.get("EDAD (EN PISCINA)", 0) or 0) for r in records])
            gramos = np.array([float(r.get("GRAMOS PROMEDIO", 0) or 0) for r in records])
            mask   = (dias > 0) & (gramos > 0)
            dias   = dias[mask]
            gramos = gramos[mask]
            if len(dias) < 3:
                return None
            coef      = np.polyfit(dias, gramos, 1)
            gr_dia_mu = float(coef[0])
            predichos = np.polyval(coef, dias)
            residuos  = gramos - predichos
            ss_res = np.sum(residuos ** 2)
            ss_tot = np.sum((gramos - np.mean(gramos)) ** 2)
            r2     = float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0
            n      = len(dias)
            s2     = ss_res / (n - 2) if n > 2 else 0
            sxx    = np.sum((dias - np.mean(dias)) ** 2)
            sigma  = float(np.sqrt(s2 / sxx)) if sxx > 0 else 0.0
            return {
                "mu":    round(gr_dia_mu, 6),
                "sigma": round(sigma, 6),
                "r2":    round(r2, 4),
                "n_obs": int(n)
            }
        except Exception as e:
            print(f"[ModelosProyecciones] Error estimar_gr_dia: {e}")
            return None

    def seleccionar_gr_dia(self, estimado: dict, param_estandar: dict,
                            alpha: float = 0.05) -> dict:
        if not estimado:
            mu = param_estandar.get("mu") if param_estandar else 0.29
            return {"valor": mu, "fuente": "estandar"}
        if not param_estandar:
            return {"valor": estimado.get("mu"), "fuente": "estimado"}
        mu_std    = float(param_estandar.get("mu", 0))
        sigma_std = float(param_estandar.get("sigma", 0))
        dist_nombre = param_estandar.get("distribucion", "normal")
        mu_est    = estimado.get("mu", 0)
        if sigma_std <= 0:
            if mu_est == mu_std:
                return {"valor": mu_std, "fuente": "estandar"}
            else:
                return {"valor": mu_est, "fuente": "estimado",
                        "ic_low": mu_std, "ic_high": mu_std}
        dist    = DISTRIBUCIONES.get(dist_nombre, stats.norm)
        ic_low  = dist.ppf(alpha / 2,     loc=mu_std, scale=sigma_std)
        ic_high = dist.ppf(1 - alpha / 2, loc=mu_std, scale=sigma_std)
        if ic_low <= mu_est <= ic_high:
            return {"valor": mu_std, "fuente": "estandar",
                    "ic_low": round(ic_low, 6), "ic_high": round(ic_high, 6)}
        else:
            return {"valor": mu_est, "fuente": "estimado",
                    "ic_low": round(ic_low, 6), "ic_high": round(ic_high, 6)}

    # ─── MODELO MORTALIDAD ──────────────────────────────────────────

    def estimar_mortalidad(self, records: list) -> dict:
        try:
            if not records:
                return None
            ultimo = records[-1]
            dias = float(ultimo.get("EDAD (EN PISCINA)", 0) or 0)
            sob  = float(ultimo.get("SOBREVIVENCIA (TRANSFERIDA)", 0) or 0)
            if dias <= 0:
                return None
            mu = round((1 - sob) / dias * 100, 6)
            return {"mu": mu, "n_obs": 1}
        except Exception as e:
            print(f"[ModelosProyecciones] Error estimar_mortalidad: {e}")
            return None

    def seleccionar_mortalidad(self, estimado: dict, param_estandar: dict,
                               estandar_curva: dict = None,
                               alpha: float = 0.05) -> dict:
        mu_est = estimado.get("mu", 0) if estimado else None

        # Si no hay estimado, negativo o cero → estándar conservador
        if mu_est is None or mu_est <= 0:
            if param_estandar and param_estandar.get("sigma", 0) > 0:
                return {"valor": param_estandar.get("mu"), "fuente": "parametros_bd"}
            else:
                return {"valor": round(estandar_curva.get("mortalidad_dia", 0) * 100, 6),
                        "fuente": "estandar_curva"}

        if not param_estandar:
            return {"valor": mu_est, "fuente": "estimado"}

        mu_std      = float(param_estandar.get("mu", 0))
        sigma_std   = float(param_estandar.get("sigma", 0))
        dist_nombre = param_estandar.get("distribucion", "normal")

        if sigma_std <= 0:
            if mu_est <= mu_std:
                return {"valor": mu_std, "fuente": "estandar",
                        "ic_low": mu_std, "ic_high": mu_std}
            else:
                return {"valor": mu_est, "fuente": "estimado",
                        "ic_low": mu_std, "ic_high": mu_std}

        dist    = DISTRIBUCIONES.get(dist_nombre, stats.norm)
        ic_low  = dist.ppf(alpha / 2,     loc=mu_std, scale=sigma_std)
        ic_high = dist.ppf(1 - alpha / 2, loc=mu_std, scale=sigma_std)

        # Solo usamos estimado si la mortalidad es PEOR que el estándar
        if mu_est > ic_high:
            return {"valor": mu_est, "fuente": "estimado",
                    "ic_low": round(ic_low, 6), "ic_high": round(ic_high, 6)}
        else:
            return {"valor": mu_std, "fuente": "estandar",
                    "ic_low": round(ic_low, 6), "ic_high": round(ic_high, 6)}
    # ─── PROYECCION INCREMENTAL ─────────────────────────────────────

    def proyectar_punto(self, ultimo: dict, dias_futuro: int,
                         gr_dia: float, mortalidad_pct: float,
                         precio_bal: float, cap: float,
                         factor: float, tipo: str,
                         precios: list, etl,
                         fca_override: float = None) -> dict:
        print(f"[DEBUG MODELO] proyectando dia={dias_futuro}")
        try:
            dias_actual    = float(ultimo.get("EDAD (EN PISCINA)") or 0)
            print(f"[DEBUG MODELO] dias_actual={dias_actual} gr_actual={ultimo.get('gr')}")
            gr_actual      = float(ultimo.get("gr") or 0)
            costo_actual   = float(ultimo.get("costo_total") or 0)
            lb_planta = float(ultimo.get("lb_planta") or 0)
            larvas_act     = float(ultimo.get("larvas_act") or 0)
            hectareas      = float(ultimo.get("hectareas") or 1)
            venta_pesca    = float(ultimo.get("venta_pesca") or 0)
            venta_raleo    = float(ultimo.get("venta_raleo") or 0)
            venta_proy     = float(ultimo.get("venta_proyectada") or 0)
            
            

            dias_delta  = dias_futuro - dias_actual
            if dias_delta <= 0:
                return None

            k = 0.05 if tipo == "entero" else 0.35

            # Gramos futuros
            gr_futuro = gr_actual + gr_dia * dias_delta

            # Larvas futuras desde el último punto real
            mort_dia       = mortalidad_pct / 100
            perdida_diaria = larvas_act * mort_dia
            larvas_futuras = max(0, larvas_act - perdida_diaria * dias_delta)
            
            larvas_transferidas = float(ultimo.get("larvas_transferidas") or 1)
            larvas_cosechadas   = float(ultimo.get("larvas_cosechadas") or 0)
            sob_proy = round((larvas_futuras + larvas_cosechadas) / larvas_transferidas, 4) \
                if larvas_transferidas > 0 else None
            
           # Biomasa futura
            gr_futuro      = gr_actual + gr_dia * dias_delta
            biomasa_futura = larvas_futuras * gr_futuro / 454 * (1 - factor)

            # Libras totales
            lb_total = lb_planta + biomasa_futura

            # Costos delta
            RANGOS_FCA = [
                {"gr_max": 15, "fca": 1.5},
                {"gr_max": 20, "fca": 1.5},
                {"gr_max": 25, "fca": 1.5},
                {"gr_max": 999, "fca": 1.8},
                ]
            def buscar_fca(gr):
                for rango in RANGOS_FCA:
                    if gr <= rango["gr_max"]:
                        return rango["fca"]
                return 1.8
            
            fca = fca_override if fca_override is not None else buscar_fca(gr_futuro)
            
            biomasa_actual  = float(ultimo.get("lb") or 0)  # lb_planta + biomasa_proyectada actual
            delta_lb = lb_total - float(ultimo.get("lb") or 0)
            delta_costo_bal = delta_lb * fca * precio_bal
            delta_costo_ap   = hectareas * dias_delta * cap
            costo_total_proy =  delta_costo_bal+delta_costo_ap+costo_actual
            
            # Venta
            precio_base  = etl.buscar_precio(gr_futuro, tipo, precios)
            precio_neto  = precio_base * (1 - k)
            venta_bio    = biomasa_futura * precio_neto
            venta_total  = max(0, venta_pesca + venta_raleo + venta_proy + venta_bio)

            costo_libra  = round(costo_total_proy / lb_total, 4) if lb_total > 0 else 0.0
            precio_libra = round(venta_total / lb_total, 4) if lb_total > 0 else 0.0
            utilidad     = venta_total - costo_total_proy
            margen       = round(utilidad / costo_total_proy * 100, 2) if costo_total_proy > 0 else None
            margen_anual = round(margen * 365 / dias_futuro, 2) if margen and dias_futuro > 0 else None

            resultado = {
                "dia":          dias_futuro,
                "gr":           round(gr_futuro, 2),
                "lb":           round(lb_total, 2),
                "costo_libra":  costo_libra,
                "precio_libra": precio_libra,
                "costo_total":  round(costo_total_proy, 2),
                "venta_total":  round(venta_total, 2),
                "margen":       margen,
                "margen_anual": margen_anual,
                "proyectado":   True,
                "sob": sob_proy,
                "precio_camaron": round(precio_base, 4), # precio base del camarón por talla/tipo usado para calcular venta biomasa
            }
            print(f"[DEBUG MODELO] resultado={resultado}")
            return resultado
        except Exception as e:
            print(f"[ModelosProyecciones] Error proyectar_punto: {e}")
            return None
        
        
    
    def seleccionar_cap(self, cap_estimado: float, param_estandar: dict,
                        alpha: float = 0.05) -> dict:
        if not param_estandar:
            return {"valor": cap_estimado, "fuente": "estimado",
                    "ic_low": "—", "ic_high": "—"}

        mu_std      = float(param_estandar.get("mu", 0))
        sigma_std   = float(param_estandar.get("sigma", 0))
        dist_nombre = param_estandar.get("distribucion", "normal")

        if sigma_std <= 0:
            if cap_estimado == mu_std:
                return {"valor": mu_std, "fuente": "estandar",
                        "ic_low": mu_std, "ic_high": mu_std}
            else:
                return {"valor": cap_estimado, "fuente": "estimado",
                        "ic_low": mu_std, "ic_high": mu_std}

        dist    = DISTRIBUCIONES.get(dist_nombre, stats.norm)
        ic_low  = dist.ppf(alpha / 2,     loc=mu_std, scale=sigma_std)
        ic_high = dist.ppf(1 - alpha / 2, loc=mu_std, scale=sigma_std)

        if ic_low <= cap_estimado <= ic_high:
            return {"valor": mu_std, "fuente": "estandar",
                    "ic_low": round(ic_low, 4), "ic_high": round(ic_high, 4)}
        else:
            return {"valor": cap_estimado, "fuente": "estimado",
                    "ic_low": round(ic_low, 4), "ic_high": round(ic_high, 4)}
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    