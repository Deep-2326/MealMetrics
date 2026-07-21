import pandas as pd

from mealmetrics.analysis.reports import build_excel_report, build_markdown_report, build_pdf_report


def test_reports_are_generated():
    metrics = {"total_orders": 2, "total_spending": 500}
    insights = ["Spending peaks in March."]
    quality = pd.DataFrame({"column": ["amount"], "missing": [0]})

    markdown = build_markdown_report(metrics, insights)
    pdf = build_pdf_report(metrics, insights)
    excel = build_excel_report(metrics, insights, quality, pd.DataFrame(), pd.DataFrame())

    assert "MealMetrics Report" in markdown
    assert pdf.startswith(b"%PDF")
    assert len(excel) > 1000
