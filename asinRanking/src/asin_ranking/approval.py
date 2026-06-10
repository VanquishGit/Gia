from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from copy import copy
from pathlib import Path
import csv
import os
import re
import tempfile

import openpyxl
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
import xlrd
from xlutils.copy import copy as copy_xls


APPROVAL_STATUS_COLUMN = "Approval Status"
IP_CONCERN_COLUMN = "IP Concern Y/N"
BLOCKER_FILL = PatternFill(fill_type="solid", fgColor="FFC7CE")

_ASIN_RE = re.compile(r"\b[A-Z0-9]{10}\b", re.IGNORECASE)


def _clean(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def _header_key(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", _clean(value).lower())


def _extract_asin(value: object) -> str:
    match = _ASIN_RE.search(_clean(value).upper())
    return match.group(0) if match else ""


def normalize_approval_status(value: object) -> str:
    raw = _clean(value)
    key = re.sub(r"[^a-z0-9]+", " ", raw.lower()).strip()
    compact = key.replace(" ", "")

    if not raw:
        return ""
    if "noteligible" in compact or "not eligible" in key:
        return "Not Eligible"
    if (
        "approvalrequired" in compact
        or "needsapproval" in compact
        or "needapproval" in compact
    ):
        return "Needs approval to sell"
    if "allowedtosell" in compact or "cansell" in compact:
        return "Allowed to sell"
    if "cansell" in compact or "approved" in compact or "eligible" in compact:
        return "Allowed to sell"
    if "restricted" in compact or "cannot sell" in key or "gated" in compact:
        return "Restricted"
    if "error" in compact or "failed" in compact or "running" in compact:
        return "Error running"
    if raw.isupper() or "_" in raw:
        return raw.replace("_", " ").title()
    return raw


def _find_column(headers: Iterable[object], candidates: set[str]) -> int | None:
    for index, value in enumerate(headers):
        if _header_key(value) in candidates:
            return index
    return None


def _find_header_row_xlsx(
    sheet: openpyxl.worksheet.worksheet.Worksheet,
) -> tuple[int, list[object]]:
    for row_index in range(1, min(sheet.max_row, 20) + 1):
        values = [cell.value for cell in sheet[row_index]]
        if (
            _find_column(values, {"asin", "displayasin", "sourceasin", "entityasin"})
            is not None
        ):
            return row_index, values
    raise ValueError(f"Could not find an ASIN header row in sheet '{sheet.title}'.")


def _find_header_row_xls(sheet: xlrd.sheet.Sheet) -> tuple[int, list[object]]:
    for row_index in range(min(sheet.nrows, 20)):
        values = sheet.row_values(row_index)
        if (
            _find_column(values, {"asin", "displayasin", "sourceasin", "entityasin"})
            is not None
        ):
            return row_index, values
    raise ValueError(f"Could not find an ASIN header row in sheet '{sheet.name}'.")


def load_approval_statuses(path: str | Path) -> dict[str, str]:
    source = Path(path).resolve()
    suffix = source.suffix.lower()
    if suffix == ".csv":
        return _load_approval_statuses_csv(source)
    if suffix in {".xlsx", ".xlsm"}:
        return _load_approval_statuses_xlsx(source)
    if suffix == ".xls":
        return _load_approval_statuses_xls(source)
    raise ValueError(f"Unsupported approval dataset type: {source.suffix}")


def _load_approval_statuses_csv(source: Path) -> dict[str, str]:
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        asin_key = headers[
            _find_column(headers, {"asin", "displayasin", "sourceasin", "entityasin"})
            or 0
        ]
        status_index = _find_column(
            headers,
            {"status", "approvalstatus", "sellingeligibility", "approvalrequirement"},
        )
        if status_index is None:
            raise ValueError("Could not find a status column in the approval CSV.")
        status_key = headers[status_index]
        return {
            asin: normalize_approval_status(row.get(status_key))
            for row in reader
            if (asin := _extract_asin(row.get(asin_key)))
        }


def _load_approval_statuses_xlsx(source: Path) -> dict[str, str]:
    workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
    try:
        for sheet in workbook.worksheets:
            try:
                header_row, headers = _find_header_row_xlsx(sheet)
            except ValueError:
                continue
            asin_col = _find_column(
                headers, {"asin", "displayasin", "sourceasin", "entityasin"}
            )
            status_col = _find_column(
                headers,
                {
                    "status",
                    "approvalstatus",
                    "sellingeligibility",
                    "approvalrequirement",
                },
            )
            if asin_col is None or status_col is None:
                continue
            statuses: dict[str, str] = {}
            for row in sheet.iter_rows(min_row=header_row + 1, values_only=True):
                asin = _extract_asin(row[asin_col] if asin_col < len(row) else "")
                if asin:
                    statuses[asin] = normalize_approval_status(
                        row[status_col] if status_col < len(row) else ""
                    )
            return statuses
    finally:
        workbook.close()
    raise ValueError("Could not find ASIN and status columns in the approval workbook.")


def _load_approval_statuses_xls(source: Path) -> dict[str, str]:
    workbook = xlrd.open_workbook(source, ignore_workbook_corruption=True)
    for sheet in workbook.sheets():
        try:
            header_row, headers = _find_header_row_xls(sheet)
        except ValueError:
            continue
        asin_col = _find_column(
            headers, {"asin", "displayasin", "sourceasin", "entityasin"}
        )
        status_col = _find_column(
            headers,
            {"status", "approvalstatus", "sellingeligibility", "approvalrequirement"},
        )
        if asin_col is None or status_col is None:
            continue
        statuses: dict[str, str] = {}
        for row_index in range(header_row + 1, sheet.nrows):
            row = sheet.row_values(row_index)
            asin = _extract_asin(row[asin_col] if asin_col < len(row) else "")
            if asin:
                statuses[asin] = normalize_approval_status(
                    row[status_col] if status_col < len(row) else ""
                )
        return statuses
    raise ValueError("Could not find ASIN and status columns in the approval workbook.")


def update_output_approval_status(
    output_workbook: str | Path,
    approval_dataset: str | Path,
    *,
    destination: str | Path | None = None,
    sheet_name: str = "Ranked Products",
) -> tuple[Path, int, int]:
    statuses = load_approval_statuses(approval_dataset)
    target = Path(output_workbook).resolve()
    destination_path = Path(destination).resolve() if destination else target
    suffix = target.suffix.lower()

    if suffix in {".xlsx", ".xlsm"}:
        matched = _update_xlsx(
            target, destination_path, statuses, sheet_name=sheet_name
        )
    elif suffix == ".xls":
        matched = _update_xls(target, destination_path, statuses, sheet_name=sheet_name)
    else:
        raise ValueError(f"Unsupported output workbook type: {target.suffix}")

    return destination_path, matched, len(statuses)


def _choose_xlsx_sheet(
    workbook: openpyxl.Workbook, sheet_name: str
) -> openpyxl.worksheet.worksheet.Worksheet:
    return (
        workbook[sheet_name]
        if sheet_name in workbook.sheetnames
        else workbook.worksheets[0]
    )


def _update_xlsx(
    source: Path, destination: Path, statuses: dict[str, str], *, sheet_name: str
) -> int:
    workbook = openpyxl.load_workbook(source)
    try:
        sheet = _choose_xlsx_sheet(workbook, sheet_name)
        header_row, headers = _find_header_row_xlsx(sheet)
        asin_col = _find_column(
            headers, {"asin", "displayasin", "sourceasin", "entityasin"}
        )
        status_col = _find_column(headers, {_header_key(APPROVAL_STATUS_COLUMN)})
        if asin_col is None:
            raise ValueError(f"Could not find an ASIN column in sheet '{sheet.title}'.")
        if status_col is None:
            status_col = len(headers)
            sheet.cell(
                row=header_row, column=status_col + 1, value=APPROVAL_STATUS_COLUMN
            )

        header_row, headers = _find_header_row_xlsx(sheet)
        asin_col = _find_column(
            headers, {"asin", "displayasin", "sourceasin", "entityasin"}
        )
        status_col = _find_column(headers, {_header_key(APPROVAL_STATUS_COLUMN)})

        # Ensure IP Concern column exists
        ip_col = _find_column(headers, {_header_key(IP_CONCERN_COLUMN)})
        if ip_col is None:
            ip_col = (status_col or 0) + 1
            sheet.cell(row=header_row, column=ip_col + 1, value=IP_CONCERN_COLUMN)
            if header_row > 1:
                _copy_cell_format(
                    sheet.cell(row=header_row - 1, column=ip_col),
                    sheet.cell(row=header_row, column=ip_col + 1),
                )
            sheet.column_dimensions[
                openpyxl.utils.get_column_letter(ip_col + 1)
            ].width = 14

        matched = 0
        metrics_by_brand: defaultdict[str, Counter[str]] = defaultdict(Counter)
        metrics_by_category: defaultdict[str, Counter[str]] = defaultdict(Counter)
        workbook_counts: Counter[str] = Counter()
        brand_col = _find_column(headers, {"brand"})
        category_col = _find_column(headers, {"category", "resolvedcategory"})
        for row_index in range(header_row + 1, sheet.max_row + 1):
            asin = _extract_asin(sheet.cell(row=row_index, column=asin_col + 1).value)
            if asin in statuses:
                status = statuses[asin]
                sheet.cell(row=row_index, column=status_col + 1, value=status)
                matched += 1
            else:
                status = _clean(sheet.cell(row=row_index, column=status_col + 1).value)

            ip_concern = _is_yes(sheet.cell(row=row_index, column=ip_col + 1).value)
            row_counts = Counter()
            if _is_not_eligible(status):
                row_counts["not_eligible"] += 1
                # highlight the entire row (skip merged cells)
                for col_idx in range(1, sheet.max_column + 1):
                    target = sheet.cell(row=row_index, column=col_idx)
                    if isinstance(target, MergedCell):
                        continue
                    target.fill = BLOCKER_FILL
            if ip_concern:
                row_counts["ip_concern"] += 1

            # Count status-level totals for the Summary snapshot
            if status:
                workbook_counts[status] += 1

            workbook_counts.update(row_counts)
            if brand_col is not None:
                brand = _clean(sheet.cell(row=row_index, column=brand_col + 1).value)
                if brand:
                    metrics_by_brand[brand].update(row_counts)
            if category_col is not None:
                category = _clean(
                    sheet.cell(row=row_index, column=category_col + 1).value
                )
                if category:
                    metrics_by_category[category].update(row_counts)

        _style_xlsx_ranked_sheet(sheet, header_row, status_col + 1, ip_col + 1)
        _update_xlsx_group_counts(workbook, "Brand Analysis", "Brand", metrics_by_brand)
        _update_xlsx_group_counts(
            workbook, "Category Metrics", "Category", metrics_by_category
        )
        _update_xlsx_summary(workbook, workbook_counts)
        _save_workbook_atomically(workbook.save, destination)
        return matched
    finally:
        workbook.close()


def _is_not_eligible(status: str) -> bool:
    compact = re.sub(r"[^a-z0-9]+", "", status.lower())
    return "noteligible" in compact


def _is_yes(value: object) -> bool:
    return _clean(value).lower() in {"y", "yes", "true", "1"}


def _copy_cell_format(source_cell, target_cell) -> None:
    if source_cell.has_style:
        target_cell._style = copy(source_cell._style)
    if source_cell.number_format:
        target_cell.number_format = source_cell.number_format
    target_cell.font = copy(source_cell.font)
    target_cell.fill = copy(source_cell.fill)
    target_cell.border = copy(source_cell.border)
    target_cell.alignment = copy(source_cell.alignment)


def _style_xlsx_approval_column(
    sheet: openpyxl.worksheet.worksheet.Worksheet, header_row: int, status_col: int
) -> None:
    source_col = max(1, status_col - 1)
    for row_index in range(1, sheet.max_row + 1):
        target_cell = sheet.cell(row=row_index, column=status_col)
        if isinstance(target_cell, MergedCell):
            continue
        _copy_cell_format(sheet.cell(row=row_index, column=source_col), target_cell)
    sheet.cell(row=header_row, column=status_col, value=APPROVAL_STATUS_COLUMN)
    if header_row > 1 and not isinstance(
        sheet.cell(row=header_row - 1, column=status_col), MergedCell
    ):
        sheet.cell(row=header_row - 1, column=status_col, value="Approval")
    sheet.column_dimensions[openpyxl.utils.get_column_letter(status_col)].width = 24


def _style_xlsx_ranked_sheet(
    sheet: openpyxl.worksheet.worksheet.Worksheet,
    header_row: int,
    status_col: int,
    ip_col: int,
) -> None:
    if sheet.title != "Ranked Products":
        _style_xlsx_approval_column(sheet, header_row, status_col)
        return

    _extend_ranked_listing_group(sheet, max(status_col, ip_col))
    _style_xlsx_approval_column(sheet, header_row, status_col)
    _style_xlsx_ip_concern_column(sheet, header_row, ip_col)


def _extend_ranked_listing_group(
    sheet: openpyxl.worksheet.worksheet.Worksheet, approval_col: int
) -> None:
    for merged in list(sheet.merged_cells.ranges):
        if (
            merged.min_row == 1
            and merged.max_row == 1
            and merged.max_col == approval_col - 1
        ):
            group_label = sheet.cell(row=1, column=merged.min_col).value
            if group_label == "Listing & Risk":
                sheet.unmerge_cells(str(merged))
                sheet.merge_cells(
                    start_row=1,
                    start_column=merged.min_col,
                    end_row=1,
                    end_column=approval_col,
                )
                sheet.cell(row=1, column=merged.min_col).value = "Listing & Risk"
                break


def _style_xlsx_ip_concern_column(
    sheet: openpyxl.worksheet.worksheet.Worksheet, header_row: int, ip_col: int
) -> None:
    source_col = max(1, ip_col - 1)
    for row_index in range(1, sheet.max_row + 1):
        target_cell = sheet.cell(row=row_index, column=ip_col)
        if isinstance(target_cell, MergedCell):
            continue
        _copy_cell_format(sheet.cell(row=row_index, column=source_col), target_cell)
    sheet.cell(row=header_row, column=ip_col, value=IP_CONCERN_COLUMN)
    sheet.column_dimensions[openpyxl.utils.get_column_letter(ip_col)].width = 14


def _append_or_find_columns(
    sheet, header_row: int, labels: list[str]
) -> dict[str, int]:
    headers = [
        sheet.cell(row=header_row, column=column).value
        for column in range(1, sheet.max_column + 1)
    ]
    columns: dict[str, int] = {}
    for label in labels:
        column_index = _find_column(headers, {_header_key(label)})
        if column_index is None:
            column = sheet.max_column + 1
            sheet.cell(row=header_row, column=column, value=label)
            _copy_cell_format(
                sheet.cell(row=header_row, column=column - 1),
                sheet.cell(row=header_row, column=column),
            )
            sheet.column_dimensions[
                openpyxl.utils.get_column_letter(column)
            ].width = max(14, len(label) + 2)
            headers.append(label)
        else:
            column = column_index + 1
        columns[label] = column
    return columns


def _update_xlsx_group_counts(
    workbook: openpyxl.Workbook,
    sheet_name: str,
    group_label: str,
    counts_by_group: defaultdict[str, Counter[str]],
) -> None:
    if sheet_name not in workbook.sheetnames:
        return
    sheet = workbook[sheet_name]
    header_row = 1
    headers = [
        sheet.cell(row=header_row, column=column).value
        for column in range(1, sheet.max_column + 1)
    ]
    group_col = _find_column(headers, {_header_key(group_label)})
    if group_col is None:
        return

    # Only expose a single restricted-products column for group sheets
    labels = ["Restricted Count"]
    columns = _append_or_find_columns(sheet, header_row, labels)
    body_style_col = max(1, min(columns[labels[0]] - 1, sheet.max_column))
    for row_index in range(header_row + 1, sheet.max_row + 1):
        group_name = _clean(sheet.cell(row=row_index, column=group_col + 1).value)
        group_counts = counts_by_group.get(group_name, Counter())
        # copy style from left neighbor and write restricted count only
        _copy_cell_format(
            sheet.cell(row=row_index, column=body_style_col),
            sheet.cell(row=row_index, column=columns[labels[0]]),
        )
        sheet.cell(
            row=row_index,
            column=columns[labels[0]],
            value=group_counts.get("restricted", 0),
        )


def _update_xlsx_summary(workbook: openpyxl.Workbook, counts: Counter[str]) -> None:
    if "Summary" not in workbook.sheetnames:
        return
    sheet = workbook["Summary"]
    anchor_row = (
        _find_summary_section(sheet, "Approval Status Snapshot") or sheet.max_row + 3
    )
    label_col = 2
    value_col = 3
    header_source = sheet.cell(row=5, column=2)
    body_source = sheet.cell(row=6, column=2)
    value_source = sheet.cell(row=6, column=5)

    sheet.cell(row=anchor_row, column=label_col, value="Approval Status Snapshot")
    _copy_cell_format(header_source, sheet.cell(row=anchor_row, column=label_col))
    # Show the key approval status totals so the snapshot is informative
    rows = [
        ("Needs approval to sell", counts.get("Needs approval to sell", 0)),
        ("Allowed to sell", counts.get("Allowed to sell", 0)),
        ("Not Eligible", counts.get("Not Eligible", 0)),
    ]
    for offset, (label, value) in enumerate(rows, start=1):
        sheet.cell(row=anchor_row + offset, column=label_col, value=label)
        sheet.cell(row=anchor_row + offset, column=value_col, value=value)
        _copy_cell_format(
            body_source, sheet.cell(row=anchor_row + offset, column=label_col)
        )
        _copy_cell_format(
            value_source, sheet.cell(row=anchor_row + offset, column=value_col)
        )


def _find_summary_section(sheet, label: str) -> int | None:
    for row in range(1, sheet.max_row + 1):
        for column in range(1, sheet.max_column + 1):
            if _clean(sheet.cell(row=row, column=column).value) == label:
                return row
    return None


def _choose_xls_sheet_index(workbook: xlrd.book.Book, sheet_name: str) -> int:
    try:
        return workbook.sheet_names().index(sheet_name)
    except ValueError:
        return 0


def _update_xls(
    source: Path, destination: Path, statuses: dict[str, str], *, sheet_name: str
) -> int:
    workbook = xlrd.open_workbook(
        source, formatting_info=True, ignore_workbook_corruption=True
    )
    sheet_index = _choose_xls_sheet_index(workbook, sheet_name)
    sheet = workbook.sheet_by_index(sheet_index)
    header_row, headers = _find_header_row_xls(sheet)
    asin_col = _find_column(
        headers, {"asin", "displayasin", "sourceasin", "entityasin"}
    )
    status_col = _find_column(headers, {_header_key(APPROVAL_STATUS_COLUMN)})
    if asin_col is None:
        raise ValueError(f"Could not find an ASIN column in sheet '{sheet.name}'.")
    if status_col is None:
        status_col = sheet.ncols

    writable = copy_xls(workbook)
    writable_sheet = writable.get_sheet(sheet_index)
    writable_sheet.write(header_row, status_col, APPROVAL_STATUS_COLUMN)

    matched = 0
    for row_index in range(header_row + 1, sheet.nrows):
        asin = _extract_asin(sheet.cell_value(row_index, asin_col))
        if asin in statuses:
            writable_sheet.write(row_index, status_col, statuses[asin])
            matched += 1

    _save_workbook_atomically(writable.save, destination)
    return matched


def _save_workbook_atomically(save_func, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        delete=False, suffix=destination.suffix, dir=destination.parent
    ) as handle:
        temp_path = Path(handle.name)
    try:
        save_func(temp_path)
        os.replace(temp_path, destination)
    finally:
        if temp_path.exists():
            temp_path.unlink()
