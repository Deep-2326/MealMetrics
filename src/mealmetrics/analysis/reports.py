from __future__ import annotations

from io import BytesIO

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def build_excel_report(
    metrics: dict[str, object],
    insights: list[str],
    quality: pd.DataFrame,
    orders: pd.DataFrame,
    delivery: pd.DataFrame,
) -> bytes:
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame([metrics]).to_excel(writer, sheet_name="Overview", index=False)
        pd.DataFrame({"insight": insights}).to_excel(writer, sheet_name="Insights", index=False)
        quality.to_excel(writer, sheet_name="Data Quality", index=False)
        if not orders.empty:
            orders.head(5000).to_excel(writer, sheet_name="Orders", index=False)
        if not delivery.empty:
            delivery.head(5000).to_excel(writer, sheet_name="Delivery", index=False)
    return buffer.getvalue()


def build_markdown_report(metrics: dict[str, object], insights: list[str]) -> str:
    lines = ["# MealMetrics Report", "", "## Overview", ""]
    for key, value in metrics.items():
        label = key.replace("_", " ").title()
        lines.append(f"- **{label}:** {value}")
    lines.extend(["", "## Insights", ""])
    lines.extend([f"- {insight}" for insight in insights])
    return "\n".join(lines)


def build_pdf_report(metrics: dict[str, object], insights: list[str]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="MealMetrics Report")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("MealMetrics Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph("Overview", styles["Heading2"]),
    ]
    for key, value in metrics.items():
        label = key.replace("_", " ").title()
        story.append(Paragraph(f"<b>{label}:</b> {value}", styles["BodyText"]))
    story.extend([Spacer(1, 12), Paragraph("Insights", styles["Heading2"])])
    for insight in insights:
        story.append(Paragraph(f"- {insight}", styles["BodyText"]))
    doc.build(story)
    return buffer.getvalue()
