"""Turn the client's Excel workbooks into clean rows ready for the database.

For every sheet in an uploaded workbook:
  1. find the data range   (the Excel Table if there is one, so pivots/totals below it are ignored)
  2. detect the sheet type (PO summary or quotations) from its headers
  3. rename columns        (messy Excel headers -> our field names)
  4. drop junk rows        (blank rows, TOTAL rows, empty location sections)
  5. convert types         ("YES " -> True, 4601545200 -> "4601545200", dates, money)
"""
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from io import BytesIO

import openpyxl
from openpyxl.utils.cell import range_boundaries
import pandas as pd


def snake(header) -> str:
    """'PR / PO NUMBER' -> 'pr_po_number', 'QUOTATION\\nNUMBER' -> 'quotation_number'."""
    return re.sub(r"[^a-z0-9]+", "_", str(header).strip().lower()).strip("_")


# snake(excel header) -> our field name. Headers not listed here are ignored.
ORDER_COLUMNS = {
    "customer_name": "customer",
    "order_date": "order_date",
    "vendor_code": "vendor_code",
    "pr_po_number": "po_number",
    "po_email_received": "po_email_received",
    "description": "description",
    "qty": "qty",
    "unit": "unit",
    "category": "category",
    "delivery_location": "delivery_location",
    "indentor_name": "indentor",
    "quotation_number": "quotation_number",
    "delivery_date": "delivery_date",
    "d_c_no": "dc_number",
    "d_c_receipt": "dc_received",
    "work_completed": "work_completed",  # new format: "WORK COMPLTED" (see ALIASES)
    "invoice_date": "invoice_date",
    "invoice_number": "invoice_number",
    "jcc": "jcc",
    "amount": "amount",
    "gst": "gst",  # new format: one "GST (CGST + SGST)" column, split into CGST and SGST when saved
    "cgst": "cgst",
    "sgst": "sgst",
    "total_amount": "total_amount",
    "print_stamp": "print_stamp",
    "grn": "grn_done",
    "purchase_bill_received": "purchase_bill_received",
    "payment_received_in_bank": "payment_received",
    "payment_received_date": "payment_date",
}

QUOTATION_COLUMNS = {
    "work_location": "work_location",
    "work_title": "work_title",
    "work_type": "work_type",
    "work_completion_status": "work_completed",
    "quote_no": "quote_number",
    "work_date": "work_date",
    "indentor": "indentor",
    "total_amount": "total_amount",
    "pr_number": "pr_number",
    "wether_booked": "booked",
    "po_number": "po_number",
    "po_status": "po_released",
    "po_amount": "po_amount",
    "print_stamp": "print_stamp",
    "invoice_no": "invoice_number",
    "grn": "grn_done",
    "money_received_in_bank": "payment_received",
    "payment_received_date": "payment_date",
    "repairing_charges_to_employee": "employee_charges",
    "payment_given_to_employee": "employee_paid",
    "repairing_payment_date": "employee_payment_date",
}

# The client's sheet layouts. A sheet is compared with the layout it's closest to, and only that
# layout's columns are reported when missing. Every column of both layouts is read if present.
OLDER_FORMAT = {  # until Nov 2026: separate CGST/SGST, PRINT + STAMP, GRN, PR NUMBER, PO STATUS...
    "orders": ["customer_name", "order_date", "vendor_code", "pr_po_number", "po_email_received", "description",
               "qty", "unit", "category", "delivery_location", "indentor_name", "quotation_number", "delivery_date",
               "d_c_no", "d_c_receipt", "invoice_date", "invoice_number", "jcc", "amount", "cgst", "sgst",
               "total_amount", "print_stamp", "grn", "purchase_bill_received", "payment_received_in_bank"],
    "quotations": ["work_location", "work_title", "work_type", "work_completion_status", "quote_no", "work_date",
                   "indentor", "total_amount", "pr_number", "wether_booked", "po_number", "po_status", "po_amount",
                   "print_stamp", "invoice_no", "grn", "money_received_in_bank"],
}
# The current sheets' own spellings of headings stored under another name ("WORK COMPLTED").
CURRENT_HEADINGS = {"orders": {"work_complted", "gst_cgst_sgst"}, "quotations": {"pr_po_number"}}
CURRENT_FORMAT = {  # the client's new sheets (Nov 2026)
    "orders": ["customer_name", "order_date", "vendor_code", "pr_po_number", "po_email_received", "description",
               "qty", "unit", "category", "delivery_location", "indentor_name", "quotation_number", "delivery_date",
               "d_c_no", "d_c_receipt", "work_completed", "invoice_date", "invoice_number", "jcc", "amount", "gst",
               "total_amount", "payment_received_in_bank", "payment_received_date"],
    "quotations": ["work_location", "quote_no", "work_title", "work_type", "work_date", "indentor",
                   "work_completion_status", "total_amount", "po_number", "po_amount", "invoice_no",
                   "money_received_in_bank", "payment_received_date", "repairing_charges_to_employee",
                   "payment_given_to_employee", "repairing_payment_date"],
}

# Other ways people write the same headings (after snake()), mapped to the ones above. Each firm's
# sheet can be worded a little differently; these all mean the same column.
ALIASES = {
    "orders": {
        "customer": "customer_name", "party": "customer_name", "party_name": "customer_name",
        "client": "customer_name", "client_name": "customer_name", "company": "customer_name",
        "date": "order_date", "po_date": "order_date",
        "po_number": "pr_po_number", "po_no": "pr_po_number", "pr_po_no": "pr_po_number", "po": "pr_po_number",
        "pr_no_po_no": "pr_po_number", "purchase_order_no": "pr_po_number", "purchase_order_number": "pr_po_number",
        "particulars": "description", "work_description": "description", "item_description": "description",
        "item": "description", "work": "description", "quantity": "qty",
        "indentor": "indentor_name", "indenter": "indentor_name", "indenter_name": "indentor_name",
        "quotation_no": "quotation_number", "quote_no": "quotation_number", "quote_number": "quotation_number",
        "dc_no": "d_c_no", "dc_number": "d_c_no", "delivery_challan_no": "d_c_no",
        "dc_receipt": "d_c_receipt", "dc_received": "d_c_receipt",
        "invoice_no": "invoice_number", "inv_no": "invoice_number", "bill_no": "invoice_number", "invoice": "invoice_number",
        "inv_date": "invoice_date", "bill_date": "invoice_date",
        "basic_amount": "amount", "taxable_amount": "amount", "taxable_value": "amount",
        "total": "total_amount", "grand_total": "total_amount", "total_amt": "total_amount", "invoice_amount": "total_amount",
        "work_complted": "work_completed", "work_complete": "work_completed", "work_done": "work_completed",
        "gst_cgst_sgst": "gst", "gst_amount": "gst", "total_gst": "gst", "cgst_sgst": "gst",
        "payment_date": "payment_received_date", "received_date": "payment_received_date",
        "payment_received": "payment_received_in_bank", "received_in_bank": "payment_received_in_bank",
        "payment_status": "payment_received_in_bank", "money_received_in_bank": "payment_received_in_bank",
    },
    "quotations": {
        "location": "work_location", "site": "work_location", "title": "work_title", "work": "work_title",
        "work_name": "work_title", "work_details": "work_title", "description": "work_title",
        "quotation_no": "quote_no", "quote_number": "quote_no", "quotation_number": "quote_no",
        "indentor_name": "indentor", "indenter": "indentor", "amount": "total_amount", "quote_amount": "total_amount",
        "pr_no": "pr_number", "po_no": "po_number", "invoice_number": "invoice_no",
        "pr_po_number": "po_number", "pr_po_no": "po_number",  # new format: one PR/PO NUMBER column
        "payment_date": "payment_received_date", "repairing_charges": "repairing_charges_to_employee",
        "employee_charges": "repairing_charges_to_employee", "employee_paid": "payment_given_to_employee",
        "payment_received": "money_received_in_bank", "payment_received_in_bank": "money_received_in_bank",
    },
}
STANDARD = {"orders": ORDER_COLUMNS, "quotations": QUOTATION_COLUMNS}
# Every heading we know in any wording, used to find which row of a sheet holds the headings.
KNOWN_HEADERS = set(ORDER_COLUMNS) | set(QUOTATION_COLUMNS) | {a for m in ALIASES.values() for a in m}

TEXT_FIELDS = {"customer", "description", "unit", "category", "delivery_location", "indentor",
               "work_location", "work_title", "work_type"}
CODE_FIELDS = {"vendor_code", "po_number", "quotation_number", "dc_number", "invoice_number",
               "jcc", "quote_number", "pr_number"}
DATE_FIELDS = {"order_date", "delivery_date", "invoice_date", "work_date", "payment_date", "employee_payment_date"}
NUMBER_FIELDS = {"qty", "amount", "gst", "cgst", "sgst", "total_amount", "po_amount", "employee_charges"}
BOOL_FIELDS = {"po_email_received", "dc_received", "print_stamp", "grn_done",
               "purchase_bill_received", "payment_received", "work_completed", "booked",
               "po_released", "employee_paid"}

# Every value the client's dropdowns allow, mapped to True/False. "NA" and blanks become None.
TRUE_WORDS = {"YES", "RECEIVED", "COMPLETE", "COMPLETED", "RELEASED"}
FALSE_WORDS = {"NO", "NOT RECEIVED", "INCOMPLETE", "NOT COMPLETED", "NOT RELEASED", "NOT YET"}
NULL_WORDS = {"", "NA", "N/A", "-"}


@dataclass
class SheetResult:
    sheet_name: str
    kind: str | None  # "orders", "quotations", or None when we don't recognise the sheet
    period: str | None = None  # "2026-05" for a monthly PO sheet, "2026-27" for a quotation year sheet
    rows: list[dict] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)  # quotation sheets: every location block, even empty ones
    warnings: list[str] = field(default_factory=list)  # imported anyway, but worth checking
    errors: list[str] = field(default_factory=list)  # this sheet can't be imported until fixed
    headers: str = ""  # the headings found, for explaining why a sheet wasn't recognised
    source: str = ""  # the Excel tab, when one tab was split into months ("PO" -> "PO · Nov 2026")

    @property
    def tab(self) -> str:
        return self.source or self.sheet_name


def split_by_month(sheet: "SheetResult") -> list["SheetResult"]:
    """A PO sheet without a month in its name holds several months (the client's running "PO" sheet).
    Each row goes to the month of its order date (or else its invoice date), and each month becomes
    its own part, so re-uploading the sheet replaces month by month and never touches other months."""
    def month(row):
        day = row.get("order_date") or row.get("invoice_date")
        return day.strftime("%Y-%m") if isinstance(day, date) else None

    groups: dict = {}
    for row in sheet.rows:
        groups.setdefault(month(row), []).append(row)
    undated = groups.pop(None, [])
    if not groups:
        sheet.errors.append(f"Can't tell which month the rows of '{sheet.sheet_name}' are for. Fill in the "
                            "order dates, or name the sheet with its month like 'JUNE - 2026'.")
        return [sheet]
    notes = [f"No month in the sheet name '{sheet.sheet_name}', so the rows were split by order date"]
    if undated:
        latest = max(groups)
        groups[latest].extend(undated)
        notes.append(f"{len(undated)} row(s) have no order or invoice date, so they were put in {period_label(latest)}")

    parts = []
    for i, (period, rows) in enumerate(sorted(groups.items())):
        parts.append(SheetResult(
            sheet_name=f"{sheet.sheet_name} · {period_label(period)}", source=sheet.sheet_name, kind="orders",
            period=period, rows=rows, headers=sheet.headers,
            warnings=notes + sheet.warnings if i == 0 else [],  # sheet-wide notes once, on the first part
        ))
    return parts


# ---------- which month / year a sheet belongs to ----------

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def period_from_sheet_name(name: str) -> str | None:
    """'MAY - 2026' -> '2026-05'. Also understands 'June 2026', 'Jun-26', '2026-06' and '06/2026'."""
    text = name.upper()
    numeric = re.search(r"\b(20\d{2})[-/ ](\d{1,2})\b", text) or re.search(r"\b(\d{1,2})[-/ ](20\d{2})\b", text)
    if numeric:
        a, b = numeric.groups()
        year, month = (int(a), int(b)) if len(a) == 4 else (int(b), int(a))
        return f"{year}-{month:02d}" if 1 <= month <= 12 else None

    month = next((i for i, m in enumerate(MONTHS, 1) if re.search(rf"\b{m}[A-Z]*\b", text)), None)
    if month is None:
        return None
    year = re.search(r"\b(20\d{2})\b", text) or re.search(r"\b(\d{2})\b", text)
    return f"{2000 + int(year.group(1)) % 100}-{month:02d}" if year else None


def period_from_dates(df: pd.DataFrame) -> str | None:
    """Fallback when the sheet name has no month: the most common invoice (or order) month."""
    for col in ("invoice_date", "order_date"):
        months = [d.strftime("%Y-%m") for d in df[col] if isinstance(d, date)]
        if months:
            return max(set(months), key=months.count)
    return None


def period_label(period: str | None) -> str:
    """'2026-05' -> 'May 2026', '2026-27' -> 'FY 2026-27'."""
    if not period:
        return "Unknown"
    match = re.fullmatch(r"(\d{4})-(\d{2})", period)
    if not match:
        return period
    year, part = match.groups()
    return date(int(year), int(part), 1).strftime("%B %Y") if 1 <= int(part) <= 12 else f"FY {period}"


def financial_year(name: str) -> str:
    """Quotation sheets are per financial year: '2026-27' stays '2026-27', anything else is kept as-is."""
    match = re.search(r"(20\d{2})\s*-\s*(\d{2})", name)
    return f"{match.group(1)}-{match.group(2)}" if match else name.strip()


# ---------- single-value converters ----------

def to_text(value):
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()  # also turns "MCD 2, 3\n" into "MCD 2, 3"
    return text or None


def to_code(value):
    """IDs like PO numbers are text, not numbers: we never do maths on them and
    they can contain letters ('SS/25-26/167'). Also stops 4601545200 becoming '4601545200.0'."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return to_text(value)


def to_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = to_text(value)
    if text is None:
        return None
    parsed = pd.to_datetime(text, dayfirst=True, errors="coerce")  # Indian dates are DD-MM-YYYY
    return None if pd.isna(parsed) else parsed.date()


def to_number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = to_text(value)
    if text is None:
        return None
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None


def to_bool(value):
    text = (to_text(value) or "").upper()
    if text in TRUE_WORDS:
        return True
    if text in FALSE_WORDS:
        return False
    if text in NULL_WORDS:
        return None
    raise ValueError(f"unexpected value {value!r}")


# ---------- sheet-level steps ----------

def table_cells(ws) -> tuple:
    """The rows of the sheet's Excel Table (header first). Without a Table: from the top until
    the first completely blank row. This is how totals, pivots and dropdown lists below are skipped."""
    if ws.tables:
        min_col, min_row, max_col, max_row = range_boundaries(next(iter(ws.tables.values())).ref)  # "A1:AA17"
        # A column typed just right of the table (e.g. a new custom column) may not have been added
        # to the table itself. Include every column whose header cell next to the table is filled.
        while ws.cell(row=min_row, column=max_col + 1).value is not None:
            max_col += 1
        return tuple(ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col))
    # No Table: the headings may sit below a title ("S S COOLING SYSTEMS - PO SUMMARY") and blank rows.
    # The heading row is the one among the first 20 with the most headings we recognise.
    top = list(ws.iter_rows(max_row=20))
    scores = [sum(snake(c.value) in KNOWN_HEADERS for c in row if c.value is not None) for row in top]
    if scores and max(scores) >= 2:
        start = scores.index(max(scores)) + 1
    else:
        start = next((r[0].row for r in top if any(c.value is not None for c in r)), 1)  # first filled row
    cells = []
    for row in ws.iter_rows(min_row=start):
        if cells and all(c.value is None for c in row):
            break  # the data ends at the first completely blank row
        cells.append(row)
    return tuple(cells)


def read_sheet(ws) -> pd.DataFrame:
    """Read the sheet's Excel Table into a DataFrame. Each row remembers its Excel row number."""
    cells = table_cells(ws)
    if not cells:
        return pd.DataFrame()
    first_row = cells[0][0].row
    headers = [snake(c.value) if c.value is not None else f"col_{i}" for i, c in enumerate(cells[0])]
    data = [[c.value for c in row] for row in cells[1:]]
    # dtype=object keeps Excel's values as-is; we convert types ourselves below.
    df = pd.DataFrame(data, columns=headers, dtype=object)
    df["excel_row"] = range(first_row + 1, first_row + 1 + len(df))
    return df


def display_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%d-%m-%Y")
    if isinstance(value, float):
        return f"{value:,.2f}".rstrip("0").rstrip(".") if not value.is_integer() else str(int(value))
    return str(value).strip()


def workbook_grid(content: bytes, max_rows: int = 2000) -> list[dict]:
    """The data area of every sheet as plain text, for showing the uploaded file in the browser."""
    wb = openpyxl.load_workbook(BytesIO(content), data_only=True)
    sheets = []
    for ws in wb.worksheets:
        cells = table_cells(ws)
        if not cells:
            sheets.append({"name": ws.title, "headers": [], "rows": []})
            continue
        headers = [display_value(c.value) for c in cells[0]]
        rows = []
        for row in cells[1:]:
            values = [display_value(c.value) for c in row]
            if any(values):  # skip blank rows
                rows.append({"excel_row": row[0].row, "cells": values})
        sheets.append({"name": ws.title, "headers": headers, "rows": rows[:max_rows], "truncated": len(rows) > max_rows})
    return sheets


def standard_names(columns, kind: str) -> dict:
    """{heading in the sheet: standard heading} for the alternative wordings in this sheet. A wording
    is only renamed when the sheet doesn't also have the standard heading itself."""
    present = set(columns)
    return {c: ALIASES[kind][c] for c in present if c in ALIASES[kind] and ALIASES[kind][c] not in present}


def detect_kind(columns) -> str | None:
    """PO summary: a customer column plus at least two other order columns (PO number, invoice number,
    date, description, amount...). Quotations: a work title plus a quote number or amount."""
    def having(kind):
        return set(columns) | set(standard_names(columns, kind).values())

    quotes = having("quotations")
    if "work_title" in quotes and ({"quote_no", "total_amount"} & quotes) and "customer_name" not in having("orders"):
        return "quotations"
    orders = having("orders")
    others = {"pr_po_number", "invoice_number", "order_date", "description", "amount", "total_amount"}
    if "customer_name" in orders and len(others & orders) >= 2:
        return "orders"
    return None


def describe_headers(columns) -> str:
    """The headings a sheet has, for error messages: 'SR NO, PARTY, DATE, ...'."""
    names = [c.replace("_", " ").upper() for c in columns if c != "excel_row" and not c.startswith("col_")]
    return ", ".join(names[:12]) + (" …" if len(names) > 12 else "") if names else "(no headings found)"


def convert_types(df: pd.DataFrame, warnings: list[str]) -> pd.DataFrame:
    for col in df.columns:
        if col in TEXT_FIELDS:
            df[col] = df[col].map(to_text)
        elif col in CODE_FIELDS:
            df[col] = df[col].map(to_code)
        elif col in DATE_FIELDS:
            df[col] = df[col].map(to_date)
        elif col in NUMBER_FIELDS:
            df[col] = df[col].map(to_number)
        elif col in BOOL_FIELDS:
            df[col] = [_bool_or_warn(v, col, row, warnings) for v, row in zip(df[col], df["excel_row"])]
    return df


def _bool_or_warn(value, col, excel_row, warnings):
    try:
        return to_bool(value)
    except ValueError as e:
        warnings.append(f"Row {excel_row}, {col}: {e}, stored as blank")
        return None


IGNORED_HEADERS = {"sr_no", "excel_row"}  # serial numbers are just row counters


def custom_value(value, field_type: str):
    """Convert a cell for an admin-defined column. Stored as JSON, so dates become 'YYYY-MM-DD'."""
    if field_type == "number":
        return to_number(value)
    if field_type == "date":
        d = to_date(value)
        return d.isoformat() if d else None
    if field_type == "yesno":
        try:
            return to_bool(value)
        except ValueError:
            return None
    return to_text(value)


def select_columns(df: pd.DataFrame, mapping: dict, warnings: list[str], custom: list[dict]) -> pd.DataFrame:
    """Rename the headers we know and keep only those. A missing column becomes blank, with a warning.
    Columns matching a custom column (same name) go into `extra`; any other column is reported."""
    kind = "orders" if mapping is ORDER_COLUMNS else "quotations"
    present = set(df.columns)
    layout = max((CURRENT_FORMAT[kind], OLDER_FORMAT[kind]), key=lambda cols: len(present & set(cols)))
    missing = [header for header in layout if header not in present]
    if missing:
        names = ", ".join(header.replace("_", " ").upper() for header in missing)
        warnings.append(f"Column(s) not found, left blank: {names}")

    found = [f for f in custom if f["key"] in df.columns]
    known = set(mapping) | IGNORED_HEADERS | {f["key"] for f in found}
    unknown = [c for c in df.columns if c not in known and not c.startswith("col_")]
    if unknown:
        names = ", ".join(c.replace("_", " ").upper() for c in unknown)
        warnings.append(f"Column(s) not imported: {names}. To keep them, add a custom column with the same name in the app, then upload again.")

    extra = []
    for _, row in df.iterrows():
        values = {f["key"]: custom_value(row[f["key"]], f["type"]) for f in found}
        values = {k: v for k, v in values.items() if v is not None}
        extra.append(values or None)

    df = df.rename(columns=mapping)
    for col in mapping.values():
        if col not in df.columns:
            df[col] = [None] * len(df)
    df["extra"] = extra
    return df[[*mapping.values(), "extra", "excel_row"]]


def clean_orders(df: pd.DataFrame, warnings: list[str], custom: list[dict] = ()) -> pd.DataFrame:
    df = select_columns(df, ORDER_COLUMNS, warnings, list(custom))
    df = convert_types(df, warnings)

    # A real order line has at least a customer or a description.
    df = df[df["customer"].notna() | df["description"].notna()]
    df = df[~df["customer"].fillna("").str.upper().isin(["TOTAL", "GRAND TOTAL"])]

    # GST: the Excel formula is AMOUNT * 9% for each of CGST and SGST. Use Excel's value when
    # present, otherwise compute it, and leave tax blank when there is no amount yet.
    # These work on whole columns at once; a missing number in pandas is NaN, not None.
    has_amount = df["amount"].notna()
    # The current sheet has one "GST (CGST + SGST)" column: half of it is CGST, half SGST.
    half_gst = (df["gst"] / 2).round(2)
    df["cgst"] = df["cgst"].fillna(half_gst)
    df["sgst"] = df["sgst"].fillna(half_gst)
    df = df.drop(columns=["gst"])
    nine_percent = (df["amount"] * 0.09).round(2)
    df["cgst"] = df["cgst"].fillna(nine_percent).round(2).where(has_amount)
    df["sgst"] = df["sgst"].fillna(nine_percent).round(2).where(has_amount)
    df["total_amount"] = (df["amount"] + df["cgst"] + df["sgst"]).round(2)

    for _, row in df.iterrows():
        if pd.isna(row["order_date"]):
            warnings.append(f"Row {row['excel_row']}: no order date ({row['description']})")
        if pd.notna(row["invoice_number"]) and pd.isna(row["amount"]):
            warnings.append(f"Row {row['excel_row']}: invoice {row['invoice_number']} has no amount")
        if pd.notna(row["amount"]) and row["amount"] < 0:
            warnings.append(f"Row {row['excel_row']}: amount is negative ({row['amount']})")
        if row["payment_received"] is True and pd.isna(row["invoice_number"]):
            warnings.append(f"Row {row['excel_row']}: marked as paid but has no invoice number")
        ordered, invoiced = row["order_date"], row["invoice_date"]
        if isinstance(ordered, date) and isinstance(invoiced, date) and invoiced < ordered:
            warnings.append(f"Row {row['excel_row']}: invoice date {invoiced:%d %b %Y} is before the order date {ordered:%d %b %Y}")
    return df


def location_names(df: pd.DataFrame) -> list[str]:
    """Every location block in the sheet, including ones with no quotations yet (KOMATSU, KCPTL...)."""
    names = [to_text(v) for v in df["work_location"]] if "work_location" in df.columns else []
    return list(dict.fromkeys(n for n in names if n and n.upper() not in ("TOTAL", "GRAND TOTAL")))


def clean_quotations(df: pd.DataFrame, warnings: list[str], custom: list[dict] = ()) -> pd.DataFrame:
    df = select_columns(df, QUOTATION_COLUMNS, warnings, list(custom))
    # The location is written once at the top of each block ("MCD 1", "FMD 4", ...),
    # so copy it down to every row of the block.
    df["work_location"] = df["work_location"].ffill()
    df = convert_types(df, warnings)

    # Drops TOTAL rows and the empty FMD / KOMATSU / KCPTL blocks.
    df = df[df["work_title"].notna()]

    # Quote numbers start again at 1 in each location block, so a repeat only matters within a location.
    numbered = df[df["quote_number"].notna()]
    dupes = numbered[numbered.duplicated(subset=["work_location", "quote_number"], keep=False)]
    for (location, quote_number), _ in dupes.groupby(["work_location", "quote_number"], dropna=False):
        warnings.append(f"Quote number {quote_number} appears more than once in {location or 'the sheet'}")
    return df


def records(df: pd.DataFrame) -> list[dict]:
    """DataFrame -> list of plain dicts, with pandas' NaN turned into None."""
    df = df.astype(object).where(df.notna(), None)
    return df.to_dict(orient="records")


def parse_workbook(content: bytes, custom_fields: dict | None = None) -> list[SheetResult]:
    """custom_fields: {"orders": [{"key": ..., "type": ...}], "quotations": [...]} from the CustomField table."""
    custom_fields = custom_fields or {}
    # data_only=True gives us the values Excel calculated, not the formulas.
    wb = openpyxl.load_workbook(BytesIO(content), data_only=True)
    results = []
    for ws in wb.worksheets:
        if ws.title.strip().lower() == "instructions":  # the template's help sheet (its example row isn't data)
            results.append(SheetResult(sheet_name=ws.title, kind=None, warnings=["Instructions, skipped"]))
            continue
        df = read_sheet(ws)
        result = SheetResult(sheet_name=ws.title, kind=detect_kind(df.columns), headers=describe_headers(df.columns))
        if result.kind:
            renamed = standard_names(df.columns, result.kind)
            if renamed:
                df = df.rename(columns=renamed)
                unusual = {a: b for a, b in renamed.items() if a not in CURRENT_HEADINGS[result.kind]}
                if unusual:  # the client's own current headings aren't worth a note
                    result.warnings.append("Read these headings as the standard ones: " + ", ".join(
                        f"{a.replace('_', ' ').upper()} → {b.replace('_', ' ').upper()}" for a, b in sorted(unusual.items())))
        if result.kind == "orders":
            cleaned = clean_orders(df, result.warnings, custom_fields.get("orders", []))
            result.rows = records(cleaned)
            # Each PO summary sheet is one month. Read it from the name, or failing that from the dates.
            result.period = period_from_sheet_name(ws.title)
            if result.period is None and result.rows:
                # The client's current layout: one running "PO" sheet with several months in it.
                results.extend(split_by_month(result))
                continue
        elif result.kind == "quotations":
            result.locations = location_names(df)
            result.rows = records(clean_quotations(df, result.warnings, custom_fields.get("quotations", [])))
            result.period = financial_year(ws.title)
        else:
            result.warnings.append("Not a PO summary or quotation sheet, skipped")
        if result.kind and not result.rows:
            # e.g. the template's quotation sheet left empty: skip it rather than block the whole file.
            # (Skipping also means an empty sheet never wipes a month that's already loaded.)
            result.kind, result.errors = None, []
            result.warnings = ["No rows filled in, skipped"]
        results.append(result)
    return results
