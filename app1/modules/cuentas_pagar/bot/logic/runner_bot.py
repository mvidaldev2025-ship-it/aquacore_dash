# modules/finanzas/cuentas_pagar/bot/runner_bot.py
import sys
import json
import asyncio
import glob
import os

CARPETA_CXP = r"C:\Galveira_Downloads\finanzas\cxp"
URL_LOGIN   = "https://hengxin.acosux.com/CloudWeb/#/modulos"


async def main(config: dict):
    from playwright.async_api import async_playwright
    from modules.cuentas_pagar.bot.logic.generador_fechas_bot import generar_fechas
    from modules.cuentas_pagar.bot.logic.renombrador_bot import renombrar_descarga, crear_vacio, eliminar_vacios

    empresas    = config["empresas"]
    fecha_desde = config["fecha_desde"]
    fecha_hasta = config["fecha_hasta"]
    usuario     = config.get("usuario")
    password    = config.get("password")
    login_auto  = config.get("login_auto", False)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            downloads_path=CARPETA_CXP,
            args=["--start-maximized"]
        )
        context = await browser.new_context(
            accept_downloads=True,
            no_viewport=True
        )
        page = await context.new_page()
        await page.goto(URL_LOGIN)

        # Login
        if login_auto and usuario and password:
            print("→ Haciendo login...")
            await page.wait_for_selector("input[name='username']", timeout=20000)
            await page.fill("input[name='username']", usuario)
            await page.fill("input[name='password']", password)
            await page.click("button[type='submit']")
            await page.wait_for_selector("text=CARTERA", timeout=20000)
            print("✓ Login exitoso")
        else:
            print("⏳ Esperando login manual...")
            await page.wait_for_selector("text=CARTERA", timeout=120000)
            print("✓ Login detectado")

        # Navegar a CxP
        print("→ Navegando a CxP...")
        await page.click("text=CARTERA")
        await page.click("text=Consultas")
        await page.click("text=Cuentas por pagar (Detallado)")
        await page.wait_for_selector("select[name='empresa']", timeout=20000)
        print("✓ En módulo CxP")

        # Limpiar carpeta antes de iniciar
        for f in glob.glob(os.path.join(CARPETA_CXP, "*")):
            try:
                os.remove(f)
            except:
                pass
        print("→ Carpeta CxP limpiada")

        fechas = generar_fechas(fecha_desde, fecha_hasta)
        print(f"→ {len(fechas)} fechas × {len(empresas)} empresas")

        primera = True

        for empresa in empresas:
            for fecha in fechas:
                print(f"→ {empresa} | {fecha}")

                await page.select_option("select[name='empresa']", label=empresa)
                await asyncio.sleep(2)
                
                # DEBUG
                count = await page.locator("[data-pc-section='clearicon']").count()
                print(f"  DEBUG clearicon: {count}")

                # Limpiar centro de produccion
                try:
                    await page.locator("[data-pc-section='clearicon']").first.click(force=True)
                    await asyncio.sleep(0.8)
                except:
                    pass

                # Fecha hasta
                await page.locator("input[name='finFecha']").fill(fecha)

                # Desmarcar cheque solo primera vez
                if primera:
                    cb = page.locator("input[name='incluirCheques']").first
                    if await cb.is_checked():
                        await cb.click()
                        await asyncio.sleep(0.3)
                    primera = False

                # Limpiar footer antes de buscar
                await page.evaluate("() => { let f = document.querySelector('footer span'); if(f) f.innerText = ''; }")

                await page.click("text=Buscar")

                # Esperar que footer cambie a Filas:
                t = 0
                footer_texto = ""
                while t < 30:
                    footer_texto = await page.evaluate("() => { let f = document.querySelector('footer span'); return f ? f.innerText : ''; }")
                    if "Filas:" in footer_texto:
                        break
                    await asyncio.sleep(0.5)
                    t += 0.5

                await asyncio.sleep(0.3)

                # Determinar si hay datos
                hay_datos = "Filas: 0" not in footer_texto and "Filas:" in footer_texto

                if not hay_datos:
                    print(f"  ⚠ Sin datos — {empresa} | {fecha}")
                    crear_vacio(CARPETA_CXP, empresa, fecha)
                else:
                    archivos_antes = set(glob.glob(os.path.join(CARPETA_CXP, "*.xlsx")))
                    await page.evaluate("() => { document.querySelector('#btnExportarDetalle').click(); }")

                    # Esperar descarga
                    t = 0
                    while t < 120:
                        descargando = glob.glob(os.path.join(CARPETA_CXP, "*.crdownload"))
                        archivos_ahora = set(glob.glob(os.path.join(CARPETA_CXP, "*.xlsx")))
                        nuevos = archivos_ahora - archivos_antes
                        if nuevos and not descargando:
                            await asyncio.sleep(0.3)
                            break
                        await asyncio.sleep(0.5)
                        t += 0.5

                    resultado = renombrar_descarga(CARPETA_CXP, empresa, fecha, archivos_antes)
                    if resultado:
                        print(f"  ✓ {os.path.basename(resultado)}")
                    else:
                        print(f"  ⚠ No se pudo renombrar — {empresa} | {fecha}")

        eliminar_vacios(CARPETA_CXP)
        print("✅ CxP completado")
        await browser.close()


if __name__ == "__main__":
    config = json.loads(sys.argv[1])
    asyncio.run(main(config))