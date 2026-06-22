"""
Runs ONE property through the full workflow, step by step, writing status
back to Excel after each step so failures are visible and resumable.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

from config.settings import (
    BOXDICE_LOGIN_URL, LEADINGAGENTS_LOGIN_URL,
    BOXDICE_STATE_FILE, LEADINGAGENTS_STATE_FILE,
    DEFAULT_TIMEOUT_MS, HEADLESS, ROOT,
)
from src import boxdice, leadingagents, excel_io


def _floor_plan_path(address: str) -> Path | None:
    """Convention: drop floor plan PDFs in data/floorplans/<address>.pdf
    ahead of a run. Returns None if not present (step gets skipped, logged)."""
    safe_name = address.replace(" ", "_").replace(",", "")
    candidate = ROOT / "data" / "floorplans" / f"{safe_name}.pdf"
    return candidate if candidate.exists() else None


def run_property(row: excel_io.PropertyRow) -> tuple[bool, str]:
    """Returns (success, last_step). Writes status to Excel along the way."""
    step = "start"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=HEADLESS)

            bd_context = browser.new_context(storage_state=str(BOXDICE_STATE_FILE))
            bd_page = bd_context.new_page()
            bd_page.set_default_timeout(DEFAULT_TIMEOUT_MS)

            la_context = browser.new_context(storage_state=str(LEADINGAGENTS_STATE_FILE))
            la_page = la_context.new_page()
            la_page.set_default_timeout(DEFAULT_TIMEOUT_MS)

            # --- Box+Dice: locate property, pull photos ---
            step = "boxdice_search"
            bd_page.goto(BOXDICE_LOGIN_URL)
            boxdice.search_property(bd_page, row.address)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "boxdice_download_photos"
            photos_dir = boxdice.download_photos(bd_page, row.address)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "boxdice_advertising_copy"
            description = boxdice.get_advertising_copy(bd_page)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "boxdice_purchaser_details"
            purchaser = boxdice.get_purchaser_details(bd_page)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "boxdice_sale_details"
            sale = boxdice.get_sale_details(bd_page)
            # Cross-reference: prefer Excel value if filled in, else use Box+Dice value
            sale_price = row.sale_price or sale["sale_price"]
            sale_date = row.sale_date or sale["sale_date"]
            excel_io.write_status(row.excel_row, "in_progress", step)

            # --- Leading Agents: find listing, push everything across ---
            step = "leadingagents_find_property"
            la_page.goto(LEADINGAGENTS_LOGIN_URL)
            leadingagents.find_property(la_page, row.address)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_upload_photos"
            leadingagents.open_media_manage_photos(la_page)
            leadingagents.upload_all_photos(la_page, photos_dir)
            leadingagents.save_listing_and_continue(la_page)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_floor_plan"
            fp_path = _floor_plan_path(row.address)
            if fp_path:
                leadingagents.add_floor_plan(la_page, fp_path)
            else:
                excel_io.write_status(row.excel_row, "in_progress", f"{step}_SKIPPED_no_file_found")
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_marketing"
            leadingagents.update_marketing(la_page, description)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_publish"
            leadingagents.publish_listing(la_page)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_add_owner"
            leadingagents.add_owner_contact(la_page, purchaser)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_transaction_listing"
            consultant = row.consultant_name or "Tavis Standen"
            leadingagents.add_transaction_listing(la_page, consultant)
            excel_io.write_status(row.excel_row, "in_progress", step)

            step = "leadingagents_mark_sold"
            leadingagents.mark_sold(la_page, sale_date, sale_price)
            excel_io.write_status(row.excel_row, "success", step)

            browser.close()
            return True, step

    except Exception as e:
        excel_io.write_status(row.excel_row, "FAILED", f"{step}: {e}")
        return False, f"{step}: {e}"
