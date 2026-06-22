"""
Reads property rows from data/properties.xlsx and writes status back after
each run, so failures are resumable and visible without opening logs.
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional
import openpyxl

from config.settings import PROPERTIES_XLSX

COLUMNS = [
    "Address", "BoxDiceListingID", "ConsultantName", "SalePrice", "SaleDate",
    "PurchaserFirstName", "PurchaserLastName", "PurchaserEmail", "PurchaserPhone",
    "PurchaserAddress", "Status", "LastStep", "LastRunAt", "TestRow",
]


@dataclass
class PropertyRow:
    excel_row: int
    address: str
    boxdice_listing_id: Optional[str]
    consultant_name: Optional[str]
    sale_price: Optional[str]
    sale_date: Optional[str]
    purchaser_first_name: Optional[str]
    purchaser_last_name: Optional[str]
    purchaser_email: Optional[str]
    purchaser_phone: Optional[str]
    purchaser_address: Optional[str]
    status: Optional[str]
    last_step: Optional[str]
    test_row: bool


def _ensure_workbook():
    if not PROPERTIES_XLSX.exists():
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Properties"
        ws.append(COLUMNS)
        ws.append([
            "2 Kenneth Street", "", "Tavis Standen", "", "",
            "", "", "", "", "", "pending", "", "", True,
        ])
        wb.save(PROPERTIES_XLSX)


def load_rows(only_test: bool = False, only_row: Optional[int] = None) -> list[PropertyRow]:
    _ensure_workbook()
    wb = openpyxl.load_workbook(PROPERTIES_XLSX)
    ws = wb.active
    header = [c.value for c in ws[1]]
    idx = {name: header.index(name) for name in COLUMNS if name in header}

    rows = []
    for r in range(2, ws.max_row + 1):
        values = [ws.cell(row=r, column=c + 1).value for c in range(len(header))]
        if values[idx["Address"]] is None:
            continue
        if only_row and r != only_row:
            continue
        is_test = bool(values[idx.get("TestRow", -1)]) if "TestRow" in idx else False
        if only_test and not is_test:
            continue
        rows.append(PropertyRow(
            excel_row=r,
            address=values[idx["Address"]],
            boxdice_listing_id=values[idx.get("BoxDiceListingID", -1)],
            consultant_name=values[idx.get("ConsultantName", -1)],
            sale_price=values[idx.get("SalePrice", -1)],
            sale_date=values[idx.get("SaleDate", -1)],
            purchaser_first_name=values[idx.get("PurchaserFirstName", -1)],
            purchaser_last_name=values[idx.get("PurchaserLastName", -1)],
            purchaser_email=values[idx.get("PurchaserEmail", -1)],
            purchaser_phone=values[idx.get("PurchaserPhone", -1)],
            purchaser_address=values[idx.get("PurchaserAddress", -1)],
            status=values[idx.get("Status", -1)],
            last_step=values[idx.get("LastStep", -1)],
            test_row=is_test,
        ))
    return rows


def write_status(excel_row: int, status: str, last_step: str):
    wb = openpyxl.load_workbook(PROPERTIES_XLSX)
    ws = wb.active
    header = [c.value for c in ws[1]]
    status_col = header.index("Status") + 1
    step_col = header.index("LastStep") + 1
    time_col = header.index("LastRunAt") + 1
    ws.cell(row=excel_row, column=status_col, value=status)
    ws.cell(row=excel_row, column=step_col, value=last_step)
    ws.cell(row=excel_row, column=time_col, value=datetime.now().isoformat(timespec="seconds"))
    wb.save(PROPERTIES_XLSX)
