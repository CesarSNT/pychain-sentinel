"""
PyChain Sentinel - Generador de Reportes PDF (Sprint 7)
Instalar: pip install reportlab

Uso:
    from reports.pdf_report import generate_audit_report
    path = generate_audit_report(blockchain, output_dir="reports/output")
"""
from __future__ import annotations

import os
import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.blockchain import PyChainSentinel

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                     Table, TableStyle, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def generate_audit_report(blockchain: "PyChainSentinel",
                           output_dir: str = "reports/output") -> str:
    if not REPORTLAB_AVAILABLE:
        raise ImportError("Instala reportlab: pip install reportlab")

    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename  = f"{output_dir}/auditoria_{timestamp}.pdf"

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm,   bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Encabezado ────────────────────────────────────────────────────────────
    title_style = ParagraphStyle(
        "Title", parent=styles["Heading1"],
        fontSize=20, textColor=colors.HexColor("#0F6E56"),
        spaceAfter=4, alignment=TA_CENTER,
    )
    story.append(Paragraph("PyChain Sentinel V2.0", title_style))
    story.append(Paragraph(
        "Reporte de Auditoría de Integridad",
        ParagraphStyle("sub", parent=styles["Normal"],
                       fontSize=12, alignment=TA_CENTER,
                       textColor=colors.HexColor("#444441")),
    ))
    story.append(Spacer(1, 0.4*cm))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#9FE1CB")))
    story.append(Spacer(1, 0.3*cm))

    # ── Metadata ──────────────────────────────────────────────────────────────
    meta_data = [
        ["Generado el:",    datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")],
        ["Total de bloques:", str(len(blockchain.chain))],
        ["Dificultad actual:", str(blockchain.difficulty)],
    ]
    meta_table = Table(meta_data, colWidths=[5*cm, 12*cm])
    meta_table.setStyle(TableStyle([
        ("FONTNAME",    (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",    (0, 0), (-1, -1), 10),
        ("TEXTCOLOR",   (0, 0), (0, -1),  colors.HexColor("#0F6E56")),
        ("FONTNAME",    (0, 0), (0, -1),  "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Resultado de la auditoría ─────────────────────────────────────────────
    is_valid, corrupt_idx, audit_msg = blockchain.audit()
    status_color = colors.HexColor("#3B6D11") if is_valid else colors.HexColor("#993C1D")
    status_bg    = colors.HexColor("#EAF3DE") if is_valid else colors.HexColor("#FAECE7")
    status_text  = "✔ CADENA ÍNTEGRA — Sin alteraciones detectadas" \
                   if is_valid else f"✘ ALERTA: Bloque #{corrupt_idx} CORRUPTO"

    audit_table = Table([[status_text]], colWidths=[17*cm])
    audit_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (0, 0), status_bg),
        ("TEXTCOLOR",    (0, 0), (0, 0), status_color),
        ("FONTNAME",     (0, 0), (0, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (0, 0), 11),
        ("ALIGN",        (0, 0), (0, 0), "CENTER"),
        ("TOPPADDING",   (0, 0), (0, 0), 8),
        ("BOTTOMPADDING",(0, 0), (0, 0), 8),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(audit_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Tabla de bloques ──────────────────────────────────────────────────────
    story.append(Paragraph(
        "Detalle de bloques",
        ParagraphStyle("h2", parent=styles["Heading2"],
                       fontSize=13, textColor=colors.HexColor("#0F6E56")),
    ))
    story.append(Spacer(1, 0.2*cm))

    headers = ["#", "Timestamp", "Responsable", "Acción", "Hash (16)", "Estado"]
    rows = [headers]
    for b in blockchain.chain:
        if isinstance(b.data, dict):
            user   = b.data.get("op", "—")
            action = b.data.get("ev", "—")
        else:
            user   = "—"
            action = str(b.data)
        rows.append([
            str(b.index),
            b.timestamp[:19].replace("T", " "),
            user[:18],
            action[:25],
            b.hash[:16] + "...",
            "OK" if b.hash == b.calculate_hash() else "⚠ ALTERADO",
        ])

    col_widths = [1.2*cm, 4.5*cm, 2.8*cm, 4.5*cm, 3.2*cm, 2*cm]
    block_table = Table(rows, colWidths=col_widths, repeatRows=1)
    block_style = TableStyle([
        # encabezado
        ("BACKGROUND",   (0, 0), (-1, 0), colors.HexColor("#085041")),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 9),
        ("ALIGN",        (0, 0), (-1, 0), "CENTER"),
        # filas
        ("FONTNAME",     (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 1), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F1EFE8")]),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#B4B2A9")),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ])
    block_table.setStyle(block_style)
    story.append(block_table)

    # ── Pie de página ─────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.8*cm))
    story.append(HRFlowable(width="100%", thickness=0.5,
                             color=colors.HexColor("#B4B2A9")))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        "Este reporte fue generado automáticamente por PyChain Sentinel V2.0. "
        "La integridad de los datos está garantizada por SHA-256.",
        ParagraphStyle("footer", parent=styles["Normal"],
                       fontSize=8, textColor=colors.HexColor("#888780"),
                       alignment=TA_CENTER),
    ))

    doc.build(story)
    return filename
