"""Styled XLSX exporter for portfolio results.

Produces workbooks styled similarly to asinRanking output:
- Summary sheet with all portfolio summaries
- Individual sheets per portfolio with breakdown + brands/ASINs
"""

from __future__ import annotations

from io import BytesIO
from typing import Any, Iterable

import xlsxwriter

from ..schemas.portfolio import BuildResponse, PortfolioResult, SelectedItem


def _safe_sheet_name(name: str) -> str:
    cleaned = "".join(ch for ch in name if ch not in r":\/?*[]")
    return cleaned[:31] if cleaned else "Sheet"


def _short_title(title: str, *, max_chars: int = 50, max_words: int = 8) -> str:
    words = title.split()
    shortened = " ".join(words[:max_words]) if words else "Untitled Portfolio"
    if len(shortened) > max_chars:
        shortened = shortened[: max_chars - 3].rstrip() + "..."
    return shortened


def _product_max_sellers(product: Any) -> int | str:
    value = getattr(product, "max_sellers_90d", None)
    return int(value) if value is not None else ""


def _add_formats(wb: xlsxwriter.Workbook) -> dict[str, Any]:
    """Create reusable cell formats matching asinRanking styling."""
    return {
        "title": wb.add_format(
            {
                "bold": True,
                "font_size": 14,
                "font_color": "#1a1a2e",
                "bottom": 2,
                "bottom_color": "#3b82f6",
            }
        ),
        "section_header": wb.add_format(
            {
                "bold": True,
                "font_size": 11,
                "bg_color": "#1e293b",
                "font_color": "#ffffff",
                "border": 1,
                "border_color": "#334155",
            }
        ),
        "col_header": wb.add_format(
            {
                "bold": True,
                "font_size": 9,
                "bg_color": "#334155",
                "font_color": "#e2e8f0",
                "border": 1,
                "border_color": "#475569",
                "text_wrap": True,
                "align": "center",
                "valign": "vcenter",
            }
        ),
        "metric_label": wb.add_format(
            {
                "bold": True,
                "font_size": 9,
                "bg_color": "#f1f5f9",
                "border": 1,
                "border_color": "#cbd5e1",
            }
        ),
        "metric_value": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#cbd5e1",
                "num_format": "#,##0.00",
            }
        ),
        "metric_value_int": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#cbd5e1",
                "num_format": "#,##0",
            }
        ),
        "metric_value_pct": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#cbd5e1",
                "num_format": "0.0%",
            }
        ),
        "currency": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#cbd5e1",
                "num_format": "£#,##0.00",
            }
        ),
        "data_cell": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#e2e8f0",
            }
        ),
        "data_cell_num": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#e2e8f0",
                "num_format": "#,##0.000",
            }
        ),
        "brand_row": wb.add_format(
            {
                "bold": True,
                "font_size": 9,
                "bg_color": "#f8fafc",
                "border": 1,
                "border_color": "#e2e8f0",
            }
        ),
        "brand_row_num": wb.add_format(
            {
                "bold": True,
                "font_size": 9,
                "bg_color": "#f8fafc",
                "border": 1,
                "border_color": "#e2e8f0",
                "num_format": "#,##0.000",
            }
        ),
        "score_good": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#e2e8f0",
                "num_format": "#,##0.000",
                "bg_color": "#dcfce7",
                "font_color": "#166534",
            }
        ),
        "score_ok": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#e2e8f0",
                "num_format": "#,##0.000",
                "bg_color": "#fef9c3",
                "font_color": "#854d0e",
            }
        ),
        "score_poor": wb.add_format(
            {
                "font_size": 9,
                "border": 1,
                "border_color": "#e2e8f0",
                "num_format": "#,##0.000",
                "bg_color": "#fecaca",
                "font_color": "#991b1b",
            }
        ),
    }


def _score_format(fmts: dict[str, Any], score: float) -> Any:
    if score >= 0.7:
        return fmts["score_good"]
    if score >= 0.4:
        return fmts["score_ok"]
    return fmts["score_poor"]


def _write_summary_sheet(
    wb: xlsxwriter.Workbook,
    fmts: dict[str, Any],
    results: list[PortfolioResult],
    workbook_title: str | None = None,
) -> None:
    ws = wb.add_worksheet("Summary")
    ws.set_column(0, 0, 28)
    ws.set_column(1, 11, 16)

    # Title
    title = (
        _short_title(f"{workbook_title} Portfolio Summary")
        if workbook_title
        else "GiantsEye Portfolio Summary"
    )
    ws.merge_range(0, 0, 0, 5, title, fmts["title"])
    row = 2

    headers = [
        "Portfolio",
        "Score",
        "Brands",
        "Products",
        "Est. Cost (£)",
        "Est. Revenue (£)",
        "Budget Used %",
        "Remaining (£)",
        "Avg Risk",
        "Level",
        "Mode",
    ]
    for col, h in enumerate(headers):
        ws.write(row, col, h, fmts["col_header"])
    row += 1

    for res in results:
        s = res.summary
        ws.write(row, 0, s.portfolio_name, fmts["data_cell"])
        ws.write_number(row, 1, float(s.portfolio_score), _score_format(fmts, s.portfolio_score))
        ws.write_number(row, 2, int(s.brands_selected), fmts["metric_value_int"])
        ws.write_number(row, 3, int(s.products_covered), fmts["metric_value_int"])
        ws.write_number(row, 4, float(s.total_estimated_cost), fmts["currency"])
        ws.write_number(row, 5, float(s.estimated_monthly_revenue), fmts["currency"])
        ws.write_number(row, 6, float(s.budget_utilisation_pct) / 100.0, fmts["metric_value_pct"])
        ws.write_number(row, 7, float(s.remaining_budget), fmts["currency"])
        ws.write(
            row,
            8,
            float(s.avg_risk_multiplier) if s.avg_risk_multiplier is not None else "",
            fmts["metric_value"],
        )
        ws.write(row, 9, str(s.level), fmts["data_cell"])
        ws.write(row, 10, str(s.presentation_mode), fmts["data_cell"])
        row += 1

    ws.autofilter(2, 0, row - 1, len(headers) - 1)


def _write_portfolio_sheet(
    wb: xlsxwriter.Workbook,
    fmts: dict[str, Any],
    portfolio: PortfolioResult,
    workbook_title: str | None = None,
) -> None:
    ws = wb.add_worksheet(_safe_sheet_name(portfolio.portfolio_name))
    ws.set_column(0, 0, 6)
    ws.set_column(1, 1, 14)
    ws.set_column(2, 2, 28)
    ws.set_column(3, 10, 14)

    # Title
    raw_title = (
        f"{workbook_title} {portfolio.portfolio_name}"
        if workbook_title
        else portfolio.portfolio_name
    )
    ws.merge_range(0, 0, 0, 5, _short_title(raw_title), fmts["title"])
    row = 2

    # Portfolio breakdown section
    s = portfolio.summary
    breakdown = [
        ("Portfolio Score", s.portfolio_score),
        ("Brands Selected", s.brands_selected),
        ("Products Covered", s.products_covered),
        ("Total Est. Cost (£)", s.total_estimated_cost),
        ("Est. Monthly Revenue (£)", s.estimated_monthly_revenue),
        ("Budget Utilisation", f"{s.budget_utilisation_pct:.1f}%"),
        ("Remaining Budget (£)", s.remaining_budget),
        ("Avg Risk Multiplier", s.avg_risk_multiplier),
        ("Level", str(s.level)),
        ("Presentation Mode", str(s.presentation_mode)),
    ]

    ws.merge_range(row, 0, row, 1, "Portfolio Breakdown", fmts["section_header"])
    row += 1
    for label, value in breakdown:
        ws.write(row, 0, label, fmts["metric_label"])
        if isinstance(value, (int, float)) and value is not None:
            ws.write_number(row, 1, float(value), fmts["metric_value"])
        else:
            ws.write(row, 1, str(value) if value is not None else "", fmts["data_cell"])
        row += 1

    row += 1

    # Determine presentation mode
    is_brand_view = str(s.presentation_mode) != "asin"

    if is_brand_view:
        _write_brand_view(ws, fmts, portfolio.selected, row)
    else:
        _write_asin_view(ws, fmts, portfolio.selected, row)


def _write_brand_view(
    ws: Any,
    fmts: dict[str, Any],
    selected: list[SelectedItem],
    start_row: int,
) -> None:
    row = start_row
    headers = ["Rank", "Brand", "Score", "Est. Revenue (£)", "Status", "Products"]
    for col, h in enumerate(headers):
        ws.write(row, col, h, fmts["col_header"])
    row += 1

    for item in selected:
        ws.merge_range(row, 0, row, 8, f"Brand: {item.brand}", fmts["section_header"])
        row += 1
        ws.write_number(row, 0, int(item.rank), fmts["brand_row"])
        ws.write(row, 1, item.brand, fmts["brand_row"])
        ws.write_number(row, 2, float(item.score), _score_format(fmts, item.score))
        ws.write_number(row, 3, float(item.estimated_revenue), fmts["currency"])
        ws.write(row, 4, item.status, fmts["brand_row"])
        ws.write_number(row, 5, len(item.products), fmts["brand_row"])
        row += 1

        # ASINs nested under brand
        if item.products:
            asin_headers = [
                "",
                "ASIN",
                "Title",
                "Score",
                "Monthly Sales",
                "Revenue (£)",
                "BB Price (£)",
                "Approval Status",
                "Max Sellers 90d",
            ]
            for col, h in enumerate(asin_headers):
                ws.write(row, col, h, fmts["col_header"])
            row += 1

            for p in item.products:
                ws.write(row, 0, "", fmts["data_cell"])
                ws.write(row, 1, p.asin, fmts["data_cell"])
                ws.write(row, 2, p.title[:50] if p.title else "", fmts["data_cell"])
                ws.write_number(
                    row, 3, float(p.final_score), _score_format(fmts, p.final_score)
                )
                ws.write_number(row, 4, float(p.monthly_sales), fmts["metric_value_int"])
                ws.write_number(row, 5, float(p.est_revenue), fmts["currency"])
                ws.write(
                    row,
                    6,
                    float(p.bb_price) if p.bb_price is not None else "",
                    fmts["currency"],
                )
                ws.write(row, 7, p.approval_status or "", fmts["data_cell"])
                max_sellers = _product_max_sellers(p)
                if max_sellers == "":
                    ws.write(row, 8, "", fmts["data_cell"])
                else:
                    ws.write_number(row, 8, max_sellers, fmts["metric_value_int"])
                row += 1

        row += 1

    ws.autofilter(start_row, 0, row - 1, 8)


def _write_asin_view(
    ws: Any,
    fmts: dict[str, Any],
    selected: list[SelectedItem],
    start_row: int,
) -> None:
    row = start_row
    headers = [
        "Rank",
        "ASIN",
        "Brand",
        "Title",
        "Score",
        "Monthly Sales",
        "Revenue (£)",
        "BB Price (£)",
        "Status",
        "Approval Status",
        "Max Sellers 90d",
    ]
    for col, h in enumerate(headers):
        ws.write(row, col, h, fmts["col_header"])
    row += 1

    for item in selected:
        if item.products:
            for p in item.products:
                ws.write_number(row, 0, int(item.rank), fmts["data_cell"])
                ws.write(row, 1, p.asin, fmts["data_cell"])
                ws.write(row, 2, p.brand, fmts["data_cell"])
                ws.write(row, 3, p.title[:50] if p.title else "", fmts["data_cell"])
                ws.write_number(
                    row, 4, float(p.final_score), _score_format(fmts, p.final_score)
                )
                ws.write_number(
                    row, 5, float(p.monthly_sales), fmts["metric_value_int"]
                )
                ws.write_number(row, 6, float(p.est_revenue), fmts["currency"])
                ws.write(
                    row,
                    7,
                    float(p.bb_price) if p.bb_price is not None else "",
                    fmts["currency"],
                )
                ws.write(row, 8, item.status, fmts["data_cell"])
                ws.write(row, 9, p.approval_status or "", fmts["data_cell"])
                max_sellers = _product_max_sellers(p)
                if max_sellers == "":
                    ws.write(row, 10, "", fmts["data_cell"])
                else:
                    ws.write_number(row, 10, max_sellers, fmts["metric_value_int"])
                row += 1
        else:
            # No nested products — write the selected item itself
            ws.write_number(row, 0, int(item.rank), fmts["data_cell"])
            ws.write(row, 1, item.asin or "", fmts["data_cell"])
            ws.write(row, 2, item.brand, fmts["data_cell"])
            ws.write(row, 3, item.title[:50] if item.title else "", fmts["data_cell"])
            ws.write_number(
                row, 4, float(item.score), _score_format(fmts, item.score)
            )
            ws.write(row, 5, "", fmts["data_cell"])
            ws.write_number(row, 6, float(item.estimated_revenue), fmts["currency"])
            ws.write(row, 7, "", fmts["data_cell"])
            ws.write(row, 8, item.status, fmts["data_cell"])
            ws.write(row, 9, "", fmts["data_cell"])
            ws.write(row, 10, "", fmts["data_cell"])
            row += 1

    ws.autofilter(start_row, 0, row - 1, len(headers) - 1)


def export_portfolios_to_xlsx_bytes(
    build_response: BuildResponse, filename: str | None = None
) -> bytes:
    bio = BytesIO()
    wb = xlsxwriter.Workbook(bio, {"in_memory": True})
    fmts = _add_formats(wb)

    results = build_response.portfolios
    workbook_title = build_response.request.portfolio_title

    # Summary sheet
    _write_summary_sheet(wb, fmts, results, workbook_title)

    # Individual portfolio sheets
    for portfolio in results:
        _write_portfolio_sheet(wb, fmts, portfolio, workbook_title)

    wb.close()
    bio.seek(0)
    return bio.read()
