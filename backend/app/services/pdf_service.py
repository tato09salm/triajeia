from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, 
                                 TableStyle, HRFlowable, PageBreak)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF
from io import BytesIO
from datetime import datetime
from typing import Optional


PALETTE = {
    "primary": colors.HexColor("#0F4C81"),
    "accent": colors.HexColor("#00A86B"),
    "critical": colors.HexColor("#D32F2F"),
    "alto": colors.HexColor("#F57C00"),
    "moderado": colors.HexColor("#FBC02D"),
    "bajo": colors.HexColor("#388E3C"),
    "light_bg": colors.HexColor("#F5F7FA"),
    "border": colors.HexColor("#CBD5E0"),
    "white": colors.white,
    "dark": colors.HexColor("#1A202C"),
}


def _truncate_name(name: str, max_len: int = 25) -> str:
    if not name:
        return "—"
    if len(name) > max_len:
        return name[:20] + "..."
    return name


def build_pdf_report(report_type: str, date_from: datetime, date_to: datetime, 
                      stats: dict) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title=f"Reporte {report_type.title()} - Sistema Triaje IA"
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=PALETTE["primary"],
        spaceAfter=6,
        fontName="Helvetica-Bold"
    )
    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=12
    )
    heading2_style = ParagraphStyle(
        "Heading2Custom",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=PALETTE["primary"],
        spaceBefore=16,
        spaceAfter=8,
        fontName="Helvetica-Bold"
    )
    normal_style = ParagraphStyle(
        "NormalCustom",
        parent=styles["Normal"],
        fontSize=10,
        textColor=PALETTE["dark"],
        leading=16
    )
    
    elements = []
    
    # ── HEADER ────────────────────────────────────────────────────────────────
    elements.append(Paragraph("🏥 SISTEMA DE TRIAJE CLÍNICO ASISTIDO POR IA", title_style))
    elements.append(Paragraph(
        f"Reporte {'Operacional' if report_type == 'operational' else 'de Gestión'} | "
        f"Período: {date_from.strftime('%d/%m/%Y')} – {date_to.strftime('%d/%m/%Y')}",
        subtitle_style
    ))
    elements.append(HRFlowable(width="100%", thickness=2, color=PALETTE["primary"]))
    elements.append(Spacer(1, 12))
    
    # ── RESUMEN EJECUTIVO ──────────────────────────────────────────────────────
    elements.append(Paragraph("Resumen Ejecutivo", heading2_style))
    
    total = stats.get("total_triages", 0)
    urgency_dist = stats.get("urgency_distribution", {})
    
    summary_data = [
        ["Métrica", "Valor", "Observación"],
        ["Total de Triajes", str(total), "En el período seleccionado"],
        ["Triajes Críticos", str(urgency_dist.get("critico", 0)), 
         f"{urgency_dist.get('critico', 0)/max(total,1)*100:.1f}% del total"],
        ["Triajes Altos", str(urgency_dist.get("alto", 0)),
         f"{urgency_dist.get('alto', 0)/max(total,1)*100:.1f}% del total"],
        ["Triajes Moderados", str(urgency_dist.get("moderado", 0)),
         f"{urgency_dist.get('moderado', 0)/max(total,1)*100:.1f}% del total"],
        ["Triajes Bajos", str(urgency_dist.get("bajo", 0)),
         f"{urgency_dist.get('bajo', 0)/max(total,1)*100:.1f}% del total"],
    ]
    
    if report_type == "operational":
        summary_data.append([
            "Tiempo Prom. Entre Triajes",
            f"{stats.get('avg_time_between_triages', 0):.1f} min",
            "Eficiencia operacional"
        ])
    else:
        summary_data.append([
            "Cumplimiento Conductas",
            f"{stats.get('conduct_compliance', 0):.1f}%",
            "Adherencia a recomendaciones IA"
        ])
    
    summary_table = Table(summary_data, colWidths=[6*cm, 3.5*cm, 8*cm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALETTE["primary"]),
        ("TEXTCOLOR", (0, 0), (-1, 0), PALETTE["white"]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALETTE["white"], PALETTE["light_bg"]]),
        ("GRID", (0, 0), (-1, -1), 0.5, PALETTE["border"]),
        ("ROWHEIGHT", (0, 0), (-1, -1), 18),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 16))
    
    # ── DISTRIBUCIÓN DE URGENCIA (PIE CHART) ──────────────────────────────────
    if total > 0:
        elements.append(Paragraph("Distribución por Nivel de Urgencia", heading2_style))
        
        pie_data = []
        pie_labels = []
        pie_colors = []
        color_map = {
            "critico": PALETTE["critical"],
            "alto": PALETTE["alto"],
            "moderado": PALETTE["moderado"],
            "bajo": PALETTE["bajo"]
        }
        
        for level, count in urgency_dist.items():
            if count > 0:
                pie_data.append(count)
                pie_labels.append(f"{level.title()}: {count}")
                pie_colors.append(color_map.get(level, colors.grey))
        
        if pie_data:
            drawing = Drawing(400, 160)
            pie = Pie()
            pie.x = 30
            pie.y = 10
            pie.width = 130
            pie.height = 130
            pie.data = pie_data
            pie.labels = pie_labels
            pie.sideLabels = 1
            for i, c in enumerate(pie_colors):
                pie.slices[i].fillColor = c
            drawing.add(pie)
            elements.append(drawing)
        
        elements.append(Spacer(1, 12))
    
    # ── SECTION ESPECÍFICA POR TIPO ──────────────────────────────────────────
    if report_type == "operational":
        _add_operational_section(elements, stats, heading2_style, normal_style)
    else:
        _add_management_section(elements, stats, heading2_style, normal_style)
    
    # ── FOOTER INFO ───────────────────────────────────────────────────────────
    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=1, color=PALETTE["border"]))
    elements.append(Paragraph(
        f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')} | "
        "Sistema de Triaje Clínico IA | Documento confidencial",
        ParagraphStyle("Footer", parent=normal_style, fontSize=8, textColor=colors.HexColor("#718096"))
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

def build_patients_pdf(patients: list) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title="Listado de Pacientes - Sistema Triaje IA"
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=PALETTE["primary"],
        spaceAfter=12,
        fontName="Helvetica-Bold"
    )
    
    elements = []
    elements.append(Paragraph("🏥 LISTADO DE PACIENTES REGISTRADOS", title_style))
    elements.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
    elements.append(Spacer(1, 12))
    elements.append(HRFlowable(width="100%", thickness=1, color=PALETTE["primary"]))
    elements.append(Spacer(1, 12))
    
    data = [["DNI", "Nombre Completo", "Edad", "Género", "HCE ID", "Triajes"]]
    for p in patients:
        data.append([
            p.get("dni", "—"),
            _truncate_name(p.get("full_name", "")),
            str(p.get("age", "—")),
            p.get("gender", "—"),
            p.get("hce_id", "—"),
            str(p.get("triage_count", 0))
        ])
    
    table = Table(data, colWidths=[2.5*cm, 6*cm, 1.5*cm, 2*cm, 3*cm, 2.5*cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALETTE["primary"]),
        ("TEXTCOLOR", (0, 0), (-1, 0), PALETTE["white"]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("GRID", (0, 0), (-1, -1), 0.5, PALETTE["border"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALETTE["white"], PALETTE["light_bg"]]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

def build_history_pdf(triages: list) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title="Historial de Triajes - Sistema Triaje IA"
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=PALETTE["primary"],
        spaceAfter=12,
        fontName="Helvetica-Bold"
    )
    
    elements = []
    elements.append(Paragraph("🏥 HISTORIAL GENERAL DE TRIAJES", title_style))
    elements.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
    elements.append(Spacer(1, 12))
    elements.append(HRFlowable(width="100%", thickness=1, color=PALETTE["primary"]))
    elements.append(Spacer(1, 12))
    
    data = [["Fecha", "Paciente", "Nivel", "Síntomas", "Estado"]]
    for t in triages:
        is_model = not isinstance(t, dict)
        
        created_at = t.created_at if is_model else t.get("created_at")
        if isinstance(created_at, str):
            try: created_at = datetime.fromisoformat(created_at.replace('Z', ''))
            except: pass
            
        patient_name = t.patient.full_name if is_model and t.patient else (t.get("patient_name") or "—")
        patient_name = _truncate_name(patient_name)
        urgency = (t.urgency_level.value if is_model else t.get("urgency_level", "—")).upper()
        symptoms = (t.main_symptoms if is_model else t.get("main_symptoms", "—"))[:40] + "..."
        status = (t.status.value if is_model else t.get("status", "—")).title()
        
        data.append([
            created_at.strftime("%d/%m/%Y %H:%M") if isinstance(created_at, datetime) else str(created_at),
            patient_name,
            urgency,
            symptoms,
            status
        ])
    
    table = Table(data, colWidths=[3.5*cm, 5*cm, 2.5*cm, 5*cm, 2*cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALETTE["primary"]),
        ("TEXTCOLOR", (0, 0), (-1, 0), PALETTE["white"]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, PALETTE["border"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALETTE["white"], PALETTE["light_bg"]]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer


def _add_operational_section(elements, stats, heading2_style, normal_style):
    elements.append(Paragraph("Triajes por Hora del Día", heading2_style))
    
    by_hour = stats.get("triages_by_hour", {})
    if by_hour:
        table_data = [["Hora", "Cantidad", "Hora", "Cantidad"]]
        hours = sorted(by_hour.keys())
        for i in range(0, len(hours), 2):
            row = [f"{hours[i]}:00", str(by_hour[hours[i]])]
            if i+1 < len(hours):
                row += [f"{hours[i+1]}:00", str(by_hour[hours[i+1]])]
            else:
                row += ["", ""]
            table_data.append(row)
        
        t = Table(table_data, colWidths=[3*cm, 3*cm, 3*cm, 3*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A5568")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ]))
        elements.append(t)
    
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Síntomas Más Frecuentes", heading2_style))
    
    top_symptoms = stats.get("top_symptoms", [])
    if top_symptoms:
        sym_data = [["Síntoma / Término", "Frecuencia"]]
        for s in top_symptoms[:10]:
            sym_data.append([s.get("symptom", ""), str(s.get("count", 0))])
        
        t = Table(sym_data, colWidths=[12*cm, 4*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A5568")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ]))
        elements.append(t)


def _add_management_section(elements, stats, heading2_style, normal_style):
    elements.append(Paragraph("Evolución Mensual de Triajes", heading2_style))
    
    monthly = stats.get("monthly_evolution", [])
    if monthly:
        m_data = [["Mes / Año", "Total Triajes", "Críticos", "Altos"]]
        for m in monthly:
            m_data.append([
                m.get("month", ""),
                str(m.get("total", 0)),
                str(m.get("critical", 0)),
                str(m.get("high", 0)),
            ])
        
        t = Table(m_data, colWidths=[5*cm, 4*cm, 3*cm, 3*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A5568")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ]))
        elements.append(t)
    
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Top 10 Pacientes con Más Triajes", heading2_style))
    
    top_patients = stats.get("top_patients", [])
    if top_patients:
        p_data = [["Paciente", "N° Triajes", "Último Triaje", "Nivel Más Frecuente"]]
        for p in top_patients[:10]:
            p_data.append([
                _truncate_name(p.get("name", "")),
                str(p.get("count", 0)),
                p.get("last_triage", ""),
                p.get("most_common_urgency", ""),
            ])
        
        t = Table(p_data, colWidths=[5*cm, 3*cm, 4*cm, 5*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A5568")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 0), (2, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ]))
        elements.append(t)
