# modules/control_costos/planificador/componentes/panel_inputs/boton_exportar_pdf/boton_exportar_pdf.py
from dash import html, Input, Output, State, dcc, no_update
import dash_bootstrap_components as dbc
import base64
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect

def boton_exportar_pdf_layout(prefijo=""):
    return html.Div([
        dbc.Button(
            [html.I(className="fas fa-file-pdf me-2"), "Exportar PDF"],
            id=f"{prefijo}btn-exportar-pdf",
            color="danger",
            outline=True,
            n_clicks=0
        ),
        dcc.Download(id=f"{prefijo}download-pdf")
    ])


def boton_exportar_pdf_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}download-pdf", "data"),
        Input(f"{prefijo}btn-exportar-pdf", "n_clicks"),
        State(f"{prefijo}store-datos-cosecha", "data"),
        State(f"{prefijo}input-cap-dia", "value"),
        State(f"{prefijo}input-fca", "value"),
        State(f"{prefijo}input-precio-bal", "value"),
        State(f"{prefijo}input-cam-pre", "value"),
        State(f"{prefijo}input-cam-eng", "value"),
        State(f"{prefijo}input-precio-larva", "value"),
        State(f"{prefijo}input-dias", "value"),
        State(f"{prefijo}input-hectareas", "value"),
        State(f"{prefijo}store-datos-sensibilidad", "data"),
        prevent_initial_call=True
    )
    def exportar_pdf(n, data, cap_dia, fca, precio_bal, cam_pre, cam_eng, precio_larva, dias, hectareas,sensibilidad):#
        #print(f"n={n}, data={bool(data)}, sensibilidad={bool(sensibilidad)}")
        if not n or not data:
            return no_update

        ct  = data['costo_total']
        vt  = data['venta_total']
        lt  = data['libras_total']
        margen = data['precio_promedio'] - data['costo_libra']

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=15*mm, leftMargin=15*mm,
                                topMargin=15*mm, bottomMargin=15*mm)
        styles = getSampleStyleSheet()
        AZUL   = colors.HexColor("#185FA5")
        OSCURO = colors.HexColor("#1a1a2e")
        VERDE  = colors.HexColor("#3B6D11")
        GRIS   = colors.HexColor("#f0f4f0")
        AMARILLO = colors.HexColor("#FAEEDA")
        VERDE_CLARO = colors.HexColor("#EAF3DE")

        h1 = ParagraphStyle("h1", fontSize=16, textColor=OSCURO, spaceAfter=4)
        h2 = ParagraphStyle("h2", fontSize=11, textColor=AZUL, spaceBefore=10, spaceAfter=4)

        elements = []

        # Título
        elements.append(Paragraph("Simulador de Escenarios — Galveira X1", h1))
        elements.append(Spacer(1, 4*mm))

        # Parámetros
        elements.append(Paragraph("Parámetros de entrada", h2))
        params = [
            ["CAP Día", f"${cap_dia}", "FCA", f"{fca}", "Días", f"{dias}", "Hectáreas", f"{hectareas}"],
            ["Precio Lb Bal.", f"${precio_bal}", "Cam m² Pre", f"{cam_pre}", "Cam m² Eng", f"{cam_eng}", "P. Millar Larva", f"${precio_larva}"],
        ]
        t_params = Table(params, colWidths=[30*mm, 20*mm, 25*mm, 20*mm, 25*mm, 20*mm, 30*mm, 20*mm])
        t_params.setStyle(TableStyle([
            ("FONTSIZE",    (0,0), (-1,-1), 8),
            ("TEXTCOLOR",   (0,0), (0,-1), AZUL),
            ("TEXTCOLOR",   (2,0), (2,-1), AZUL),
            ("TEXTCOLOR",   (4,0), (4,-1), AZUL),
            ("TEXTCOLOR",   (6,0), (6,-1), AZUL),
            ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTNAME",    (2,0), (2,-1), "Helvetica-Bold"),
            ("FONTNAME",    (4,0), (4,-1), "Helvetica-Bold"),
            ("FONTNAME",    (6,0), (6,-1), "Helvetica-Bold"),
            ("BACKGROUND",  (0,0), (-1,-1), colors.HexColor("#f5f8ff")),
            ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#d0d0d0")),
            ("PADDING",     (0,0), (-1,-1), 4),
        ]))
        elements.append(t_params)
        elements.append(Spacer(1, 4*mm))

        # KPIs
        elements.append(Paragraph("Resultados clave", h2))
        kpis = [
            ["Precio promedio", f"${data['precio_promedio']:.4f}",
             "Costo libra",     f"${data['costo_libra']:.4f}",
             "Margen",          f"${margen:.4f}",
             "ROE",             f"{data['roe']:.2f}%"],
            ["ROE anual",       f"{data['roe_anual']:.2f}%",
             "Sob. engorde",    f"{data['sob_engorde']:.2f}%",
             "Sob. neta",       f"{data['sob_neta']:.2f}%",
             "Libras total",    f"{lt:,.2f}"],
        ]
        t_kpis = Table(kpis, colWidths=[30*mm, 20*mm, 25*mm, 20*mm, 20*mm, 20*mm, 20*mm, 20*mm])
        t_kpis.setStyle(TableStyle([
            ("FONTSIZE",   (0,0), (-1,-1), 8),
            ("TEXTCOLOR",  (0,0), (0,-1), colors.HexColor("#555")),
            ("TEXTCOLOR",  (2,0), (2,-1), colors.HexColor("#555")),
            ("TEXTCOLOR",  (4,0), (4,-1), colors.HexColor("#555")),
            ("TEXTCOLOR",  (6,0), (6,-1), colors.HexColor("#555")),
            ("FONTNAME",   (1,0), (1,-1), "Helvetica-Bold"),
            ("FONTNAME",   (3,0), (3,-1), "Helvetica-Bold"),
            ("FONTNAME",   (5,0), (5,-1), "Helvetica-Bold"),
            ("FONTNAME",   (7,0), (7,-1), "Helvetica-Bold"),
            ("TEXTCOLOR",  (1,0), (1,0), VERDE),
            ("TEXTCOLOR",  (3,0), (3,0), VERDE),
            ("TEXTCOLOR",  (5,0), (5,0), VERDE),
            ("TEXTCOLOR",  (7,0), (7,0), VERDE),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#d0d0d0")),
            ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f9f9f9")),
            ("PADDING",    (0,0), (-1,-1), 4),
        ]))
        elements.append(t_kpis)
        elements.append(Spacer(1, 4*mm))

        # Resumen financiero
        elements.append(Paragraph("Resumen financiero", h2))
        fin_data = [
            ["Item", "Valor", "$/lb", "% s/ Costo", "% s/ Venta"],
            ["Venta Total",       f"${vt:,.2f}", f"${vt/lt:.4f}", f"{vt/ct*100:.2f}%", "100.00%"],
            ["Costo Total",       f"${ct:,.2f}", f"${ct/lt:.4f}", "100.00%",            f"{ct/vt*100:.2f}%"],
            ["  Costo Larva",     f"${data['costo_larva']:,.2f}", f"${data['costo_larva']/lt:.4f}", f"{data['costo_larva']/ct*100:.2f}%", f"{data['costo_larva']/vt*100:.2f}%"],
            ["  Costo Balanceado",f"${data['costo_balanceado']:,.2f}", f"${data['costo_balanceado']/lt:.4f}", f"{data['costo_balanceado']/ct*100:.2f}%", f"{data['costo_balanceado']/vt*100:.2f}%"],
            ["  Costo CAP",       f"${data['costo_cap']:,.2f}", f"${data['costo_cap']/lt:.4f}", f"{data['costo_cap']/ct*100:.2f}%", f"{data['costo_cap']/vt*100:.2f}%"],
            ["Resultado",         f"${data['resultado']:,.2f}", f"${data['resultado']/lt:.4f}", f"{data['roe']:.2f}%", f"{data['resultado']/vt*100:.2f}%"],
        ]
        t_fin = Table(fin_data, colWidths=[55*mm, 35*mm, 28*mm, 28*mm, 28*mm])
        t_fin.setStyle(TableStyle([
            ("FONTSIZE",    (0,0), (-1,-1), 8),
            ("BACKGROUND",  (0,0), (-1,0), OSCURO),
            ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("BACKGROUND",  (0,1), (-1,1), GRIS),
            ("BACKGROUND",  (0,2), (-1,2), GRIS),
            ("BACKGROUND",  (0,6), (-1,6), GRIS),
            ("TEXTCOLOR",   (1,1), (1,1), VERDE),
            ("TEXTCOLOR",   (1,6), (1,6), VERDE),
            ("FONTNAME",    (0,1), (-1,2), "Helvetica-Bold"),
            ("FONTNAME",    (0,6), (-1,6), "Helvetica-Bold"),
            ("ALIGN",       (1,0), (-1,-1), "RIGHT"),
            ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#d0d0d0")),
            ("PADDING",     (0,0), (-1,-1), 4),
        ]))
        elements.append(t_fin)
        elements.append(Spacer(1, 4*mm))

        # Tabla eventos
        elements.append(Paragraph("Desglose por evento", h2))
        ev_header = [["Evento", "Tipo", "Cam m²", "Gramos", "Libras", "Precio", "Venta"]]
        ev_rows = []
        for ev in data["eventos"]:
            ev_rows.append([
                ev["label"],
                ev.get("tipo", "entero").capitalize(),
                f"{ev['cam_m2']:.2f}",
                f"{ev['gramos']:.2f}",
                f"{ev['libras']:,.2f}",
                f"${ev['precio']:.4f}",
                f"${ev['venta']:,.2f}",
            ])
        ev_rows.append([
            "Total / Gr neto pond.", "",
            f"{sum(ev['cam_m2'] for ev in data['eventos']):.2f}",
            f"{data['gramos_neto']:.2f}",
            f"{lt:,.2f}",
            f"${data['precio_promedio']:.4f}",
            f"${vt:,.2f}",
        ])
        t_ev = Table(ev_header + ev_rows, colWidths=[38*mm, 18*mm, 18*mm, 18*mm, 24*mm, 22*mm, 26*mm])
        
        ev_styles = [
            ("FONTSIZE",   (0,0), (-1,-1), 8),
            ("BACKGROUND", (0,0), (-1,0), OSCURO),
            ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
            ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTNAME",   (0,-1), (-1,-1), "Helvetica-Bold"),
            ("BACKGROUND", (0,-1), (-1,-1), GRIS),
            ("ALIGN",      (1,0), (-1,-1), "RIGHT"),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#d0d0d0")),
            ("PADDING",    (0,0), (-1,-1), 4),
        ]
        for i, ev in enumerate(data["eventos"], start=1):
            bg = AMARILLO if "Raleo" in ev["label"] else VERDE_CLARO
            ev_styles.append(("BACKGROUND", (0,i), (-1,i), bg))
        
        t_ev.setStyle(TableStyle(ev_styles))
        elements.append(t_ev)
        
        if sensibilidad:
            elements.append(Spacer(1, 4*mm))
            elements.append(Paragraph("Análisis de sensibilidad", h2))
    
        COLORES_SENS = {
            "rojo":    "#A32D2D",
            "naranja": "#EF9F27",
            "verde":   "#3B6D11"
        }
    
        sens_data = [["Variable", "Actual", "Límite", "Variación", "Margen"]]
        for item in sensibilidad:
            signo = "+" if item["variacion"] > 0 else ""
            pct = min(abs(item["variacion"]), 100)
            color_hex = COLORES_SENS[item["color"]]
            d = Drawing(50, 8)
            d.add(Rect(0, 0, pct/100*50, 8,
                       fillColor=colors.HexColor(color_hex),
                       strokeColor=None))
            sens_data.append([
                item["variable"],
                item["actual"],
                item["limite"],
                f"{signo}{item['variacion']:.1f}%",
                d
            ])
    
        t_sens = Table(sens_data, colWidths=[50*mm, 28*mm, 28*mm, 28*mm, 25*mm])
    
        ev_styles_sens = [
            ("FONTSIZE",   (0,0), (-1,-1), 8),
            ("BACKGROUND", (0,0), (-1,0), OSCURO),
            ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
            ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
            ("ALIGN",      (1,0), (-1,-1), "RIGHT"),
            ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#d0d0d0")),
            ("PADDING",    (0,0), (-1,-1), 4),
        ]
        for i, item in enumerate(sensibilidad, start=1):
            ev_styles_sens.append(("TEXTCOLOR", (3,i), (3,i), colors.HexColor(COLORES_SENS[item["color"]])))
            ev_styles_sens.append(("FONTNAME",  (3,i), (3,i), "Helvetica-Bold"))
    
        t_sens.setStyle(TableStyle(ev_styles_sens))
        elements.append(t_sens)

        doc.build(elements)
        buffer.seek(0)
        pdf_b64 = base64.b64encode(buffer.read()).decode()

        return dict(
            content=pdf_b64,
            filename="simulador_escenario.pdf",
            base64=True,
            type="application/pdf"
        )