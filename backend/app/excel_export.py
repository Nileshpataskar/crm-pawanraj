"""Export orders and quotations to Excel, for backup.

The file uses the client's own column headings and one sheet per month ("MAY - 2026") or per
quotation year ("2026-27"), so a backup can be restored simply by uploading it again.
"""
from datetime import date
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import CustomField

# (Excel heading, field), in the client's current layout (Nov 2026). Each heading maps back to the
# same field when the file is uploaded. "gst" is CGST + SGST together, like their sheet.
ORDER_EXPORT = [
    ("SR.NO.", None), ("CUSTOMER NAME", "customer"), ("ORDER DATE", "order_date"), ("VENDOR CODE", "vendor_code"),
    ("PR / PO NUMBER", "po_number"), ("PO EMAIL RECEIVED", "po_email_received"), ("DESCRIPTION", "description"),
    ("QTY", "qty"), ("UNIT", "unit"), ("CATEGORY", "category"), ("DELIVERY LOCATION", "delivery_location"),
    ("INDENTOR NAME", "indentor"), ("QUOTATION NUMBER", "quotation_number"), ("DELIVERY DATE", "delivery_date"),
    ("D C NO.", "dc_number"), ("D C RECEIPT", "dc_received"), ("WORK COMPLTED", "work_completed"),
    ("INVOICE DATE", "invoice_date"), ("INVOICE NUMBER", "invoice_number"), ("JCC", "jcc"), ("AMOUNT", "amount"),
    ("GST (CGST + SGST)", "gst"), ("TOTAL AMOUNT", "total_amount"), ("PAYMENT RECEIVED IN BANK", "payment_received"),
    ("PAYMENT RECEIVED DATE", "payment_date"),
]
QUOTATION_EXPORT = [
    ("WORK LOCATION", "work_location"), ("QUOTE NO.", "quote_number"), ("WORK TITLE", "work_title"),
    ("WORK TYPE", "work_type"), ("WORK DATE", "work_date"), ("INDENTOR", "indentor"),
    ("WORK COMPLETION STATUS", "work_completed"), ("TOTAL AMOUNT", "total_amount"), ("PR/PO NUMBER", "po_number"),
    ("PO AMOUNT", "po_amount"), ("INVOICE NO.", "invoice_number"), ("MONEY RECEIVED IN BANK", "payment_received"),
    ("PAYMENT RECEIVED DATE", "payment_date"), ("REPAIRING CHARGES TO EMPLOYEE", "employee_charges"),
    ("PAYMENT GIVEN TO EMPLOYEE", "employee_paid"), ("REPAIRING PAYMENT DATE", "employee_payment_date"),
]
# Columns of the older layout. Exported only when some row has a value in them, so backups of older
# data stay complete but the template and new data use the current layout.
OLDER_EXPORT = {
    "orders": [("PRINT + STAMP", "print_stamp"), ("GRN", "grn_done"), ("PURCHASE BILL RECEIVED", "purchase_bill_received")],
    "quotations": [("PR NUMBER", "pr_number"), ("WETHER BOOKED", "booked"), ("PO STATUS", "po_released"),
                   ("PRINT + STAMP", "print_stamp"), ("GRN", "grn_done")],
}

# Yes/no columns use the same words as the client's dropdowns. Anything not listed: YES / NO.
BOOL_WORDS = {
    "orders": {"dc_received": ("RECEIVED", "NOT RECEIVED"), "grn_done": ("COMPLETE", "INCOMPLETE")},
    "quotations": {"work_completed": ("COMPLETED", "NOT COMPLETED"), "po_released": ("RELEASED", "NOT RELEASED"),
                   "booked": ("YES", "NOT YET")},
}
MONEY_FIELDS = {"amount", "gst", "cgst", "sgst", "total_amount", "po_amount", "employee_charges"}


def field_value(row, field: str):
    """A row's value for an export column. "gst" isn't stored: it's CGST + SGST."""
    if field == "gst":
        return round((row.cgst or 0) + (row.sgst or 0), 2) if row.cgst is not None or row.sgst is not None else None
    return getattr(row, field)

# Which Excel column each table column of the app stands for, so a custom column placed after
# "Invoice" in the app is also placed after INVOICE NUMBER in the export.
TABLE_TO_EXCEL = {
    "orders": {"invoice": "invoice_number", "status": "payment_received"},
    "quotations": {"po_number": "po_amount", "status": "payment_received"},
}

HEADER_FILL = PatternFill("solid", fgColor="23824F")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def sheet_title(entity: str, period: str | None) -> str:
    """'2026-05' -> 'MAY - 2026' (the client's own naming); quotation years stay '2026-27'."""
    if entity == "orders" and period and len(period) == 7:
        year, month = period.split("-")
        return f"{date(int(year), int(month), 1).strftime('%B').upper()} - {year}"
    return (period or "Other")[:31].replace("/", "-")


def cell_value(entity: str, field: str, value):
    if isinstance(value, bool):
        yes, no = BOOL_WORDS[entity].get(field, ("YES", "NO"))
        return yes if value else no
    return value


def custom_cell(field: CustomField, value):
    if value is None:
        return None
    if field.type == "yesno":
        return "YES" if value else "NO"
    if field.type == "date":
        return date.fromisoformat(value)
    return value


def export_columns(entity: str, fields: list[CustomField], order: list[str]) -> list:
    """The standard Excel columns with each custom column (a CustomField) slotted in after the
    standard column it follows in the app's column order."""
    standard = ORDER_EXPORT if entity == "orders" else QUOTATION_EXPORT
    by_key = {f"custom:{f.id}": f for f in fields}
    after = {}  # excel field (None = very first) -> custom columns that follow it
    anchor = None
    for key in order:
        if key in by_key:
            after.setdefault(anchor, []).append(by_key.pop(key))
        else:
            anchor = TABLE_TO_EXCEL[entity].get(key, key)
    after.setdefault("payment_received", []).extend(by_key.values())  # not in the order: at the end

    columns = list(after.get(None, []))
    for heading, field in standard:
        columns.append((heading, field))
        columns += after.get(field, [])
    return columns


def add_sheet(wb: Workbook, entity: str, title: str, rows: list, fields: list[CustomField], order: list[str]):
    ws = wb.create_sheet(title)
    columns = export_columns(entity, fields, order)
    columns += [c for c in OLDER_EXPORT[entity] if any(getattr(r, c[1]) is not None for r in rows)]
    ws.append([c.label.upper() if isinstance(c, CustomField) else c[0] for c in columns])
    for number, row in enumerate(rows, 1):
        values = []
        for c in columns:
            if isinstance(c, CustomField):
                values.append(custom_cell(c, (row.extra or {}).get(c.key)))
            else:
                values.append(number if c[1] is None else cell_value(entity, c[1], field_value(row, c[1])))
        ws.append(values)

    # Formatting: green bold header, frozen header row, filter buttons, dates and rupees.
    for cell in ws[1]:
        cell.fill, cell.font = HEADER_FILL, HEADER_FONT
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    all_fields = [None if isinstance(c, CustomField) else c[1] for c in columns]
    for i, field in enumerate(all_fields, 1):
        letter = get_column_letter(i)
        longest = max((len(str(c.value)) for c in ws[letter] if c.value is not None), default=8)
        ws.column_dimensions[letter].width = min(max(longest + 2, 10), 50)
        for c in ws[letter][1:]:
            if isinstance(c.value, date):
                c.number_format = "DD-MM-YYYY"
            elif field in MONEY_FIELDS:
                c.number_format = "#,##0.00"


def build_workbook(sheets: list[tuple[str, str | None, list]], fields: dict[str, list[CustomField]],
                   orders: dict[str, list[str]]) -> bytes:
    """sheets: (entity, period, rows) in the order they should appear. orders: column order per entity."""
    wb = Workbook()
    wb.remove(wb.active)
    for entity, period, rows in sheets:
        add_sheet(wb, entity, sheet_title(entity, period), rows, fields.get(entity, []), orders.get(entity, []))
    if not wb.worksheets:
        wb.create_sheet("No data").append(["Nothing to export yet"])
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


# ---------- empty template for the client to fill in ----------

TEMPLATE_ROWS = 500  # rows that get dropdowns and date/rupee formatting
DATE_FIELDS = {"order_date", "delivery_date", "invoice_date", "work_date", "payment_date", "employee_payment_date"}
NOTE_FONT = Font(color="555555")

EXAMPLE_ORDER = {
    "customer": "BFL", "order_date": date(2026, 6, 4), "vendor_code": "67791", "po_number": "4601545200",
    "po_email_received": "YES", "description": "MCD 2 - MD 3 LINE PACKING CABIN PARTITION WORK", "category": "SERVICE",
    "delivery_location": "BARAMATI", "indentor": "MR. VINAYAK KACHARE", "quotation_number": "SS/26-27/50",
    "work_completed": "YES", "invoice_date": date(2026, 6, 10), "invoice_number": "24", "amount": 14000,
    "gst": 2520, "total_amount": 16520, "payment_received": "YES", "payment_date": date(2026, 6, 30),
}

INSTRUCTIONS = [
    ("How to use this file", None),
    ("1. Fill the month sheet: one row per PO line. Leave a column empty if you don't have it yet.", None),
    ("2. One running sheet is fine: each row is filed under the month of its ORDER DATE. (Or keep a sheet per", None),
    ("   month named like  JUNE - 2026 .) Uploading again replaces those months, other months are kept.", None),
    ("3. Quotations go on the year sheet, named by financial year, like  2026-27 .", None),
    ("4. Don't rename the green headings and keep the headings in row 1. Extra columns you add are listed in the "
     "upload preview; add them as custom columns in the app to keep them.", None),
    ("5. Dates as DD-MM-YYYY. Yes/no columns have a dropdown.", None),
    ("6. GST (CGST + SGST): leave empty and the app works out 18% (9% + 9%). TOTAL AMOUNT is worked out too.", None),
    ("   Quotations: fill REPAIRING CHARGES TO EMPLOYEE and PAYMENT GIVEN TO EMPLOYEE to track what staff are owed.", None),
    ("7. In the app: Upload Excel > choose the firm > drop this file. You'll see a preview before anything is saved.", None),
    ("   Uploading the same month again replaces that month. A new month is added.", None),
    ("", None),
    ("Example PO line (don't copy this row into the month sheet unless it's real):", None),
]


def add_dropdowns_and_formats(ws, entity: str, columns: list):
    """Dropdowns for yes/no columns, date and rupee formats, on the empty rows of a template sheet."""
    from openpyxl.worksheet.datavalidation import DataValidation

    last = TEMPLATE_ROWS + 1
    for i, column in enumerate(columns, 1):
        letter = get_column_letter(i)
        if isinstance(column, CustomField):
            field, is_yes_no, is_date = None, column.type == "yesno", column.type == "date"
        else:
            field = column[1]
            is_yes_no = field in BOOL_FIELDS_BY_ENTITY[entity]
            is_date = field in DATE_FIELDS
        if is_yes_no:
            yes, no = BOOL_WORDS[entity].get(field, ("YES", "NO")) if field else ("YES", "NO")
            rule = DataValidation(type="list", formula1=f'"{yes},{no},NA"', allow_blank=True)
            rule.error, rule.errorTitle = f"Choose {yes}, {no} or NA", "Not in the list"
            ws.add_data_validation(rule)
            rule.add(f"{letter}2:{letter}{last}")
        if is_date or field in MONEY_FIELDS:
            for (cell,) in ws.iter_rows(min_row=2, max_row=last, min_col=i, max_col=i):
                cell.number_format = "DD-MM-YYYY" if is_date else "#,##0.00"
        ws.column_dimensions[letter].width = 14 if (is_date or is_yes_no) else max(ws.column_dimensions[letter].width or 0, 14)


# Yes/no fields of each kind (the importer turns their words into true/false).
BOOL_FIELDS_BY_ENTITY = {
    "orders": {"po_email_received", "dc_received", "work_completed", "print_stamp", "grn_done",
               "purchase_bill_received", "payment_received"},
    "quotations": {"work_completed", "booked", "po_released", "print_stamp", "grn_done", "payment_received",
                   "employee_paid"},
}


def build_template(fields: dict[str, list[CustomField]], orders: dict[str, list[str]], today: date | None = None) -> bytes:
    """An empty workbook in exactly the layout the importer reads: an instructions sheet, the running
    "PO" sheet and this financial year's quotation sheet, with the custom columns."""
    today = today or date.today()
    start = today.year if today.month >= 4 else today.year - 1
    year = f"{start}-{(start + 1) % 100:02d}"

    wb = Workbook()
    guide = wb.active
    guide.title = "Instructions"
    guide.column_dimensions["A"].width = 120
    for i, (text, _) in enumerate(INSTRUCTIONS, 1):
        guide.cell(row=i, column=1, value=text).font = Font(bold=True, size=14) if i == 1 else NOTE_FONT

    # "PO": the client's running sheet (rows go to the month of their order date), as in their own file.
    for entity, title in (("orders", "PO"), ("quotations", year)):
        add_sheet(wb, entity, title, [], fields.get(entity, []), orders.get(entity, []))
        ws = wb[title]
        add_dropdowns_and_formats(ws, entity, export_columns(entity, fields.get(entity, []), orders.get(entity, [])))

    # The example row, on the instructions sheet so it's never uploaded by accident.
    columns = export_columns("orders", fields.get("orders", []), orders.get("orders", []))
    first = len(INSTRUCTIONS) + 1
    for j, column in enumerate(columns, 1):
        heading = column.label.upper() if isinstance(column, CustomField) else column[0]
        head = guide.cell(row=first, column=j, value=heading)
        head.fill, head.font = HEADER_FILL, HEADER_FONT
        value = 1 if not isinstance(column, CustomField) and column[1] is None else \
            (None if isinstance(column, CustomField) else EXAMPLE_ORDER.get(column[1]))
        cell = guide.cell(row=first + 1, column=j, value=value)
        if isinstance(value, date):
            cell.number_format = "DD-MM-YYYY"
        if j > 1:
            guide.column_dimensions[get_column_letter(j)].width = 18
    guide.column_dimensions["A"].width = 120

    out = BytesIO()
    wb.save(out)
    return out.getvalue()
