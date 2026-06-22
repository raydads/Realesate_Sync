"""
Box+Dice page actions. Every function = one step from the workflow.
Selectors marked TODO-SELECTOR need to be captured with `playwright codegen`
(see README) — logic/flow around them is done.
"""
import zipfile
from pathlib import Path
from playwright.sync_api import Page

from config.settings import DOWNLOAD_DIR


def search_property(page: Page, address: str):
    """
    Box+Dice: search property by address (quick search overlay), click the
    matching result under "Properties", which navigates to #properties/<id>.

    Confirmed from real HTML: input[name='quick_search'], and results render
    as <a href="#properties/4417">2 Kenneth Street, LONGUEVILLE</a> inside
    .searched-properties-region.
    """
    page.click(".bd-nav-text:has-text('Search')")  # TODO-SELECTOR: confirm the element that OPENS the search overlay (only saw the overlay itself, not its trigger)
    page.fill("input[name='quick_search']", address)
    page.wait_for_selector(".searched-properties-region")  # results are debounced/async
    page.click(f".searched-properties-region a:has-text('{address}')")
    page.wait_for_load_state("networkidle")


def download_photos(page: Page, address: str) -> Path:
    """
    Confirmed from real HTML: clicking the property's main image (the
    a.js-edit-images overlay) opens the Manage Photos modal. Inside it:
    input.js-select-all checks every photo, which enables
    button.js-download-selected (it's `disabled` until something is
    selected) — clicking it triggers the zip download.
    """
    page.click("a.js-edit-images")
    page.wait_for_selector(".js-photos")  # modal content loaded

    page.check("input.js-select-all")
    page.wait_for_selector("button.js-download-selected:not([disabled])")

    with page.expect_download() as download_info:
        page.click("button.js-download-selected")
    download = download_info.value

    safe_name = address.replace(" ", "_").replace(",", "")
    dest_zip = DOWNLOAD_DIR / f"{safe_name}.zip"
    download.save_as(dest_zip)

    extract_dir = DOWNLOAD_DIR / safe_name
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest_zip, "r") as zf:
        zf.extractall(extract_dir)

    return extract_dir


def get_advertising_copy(page: Page) -> str:
    """
    Confirmed from real HTML: a.js-edit-copy is the edit (pencil) icon next
    to the advertising copy block. Clicking it swaps the display into
    textarea[name='copy_text'], which Box+Dice's data-binding
    (bind-form-controls) populates with the existing copy — so reading its
    value after clicking edit gives us the current text without needing to
    parse the pre-edit display markup at all.
    """
    page.click("a.js-edit-copy")
    page.wait_for_selector("textarea[name='copy_text']")
    return page.input_value("textarea[name='copy_text']")


def get_sale_details(page: Page) -> dict:
    """Pull sale price and sale date for cross-referencing against
    Leading Agents' transaction update."""
    sale_price = page.locator(".sale-price").inner_text()  # TODO-SELECTOR
    sale_date = page.locator(".sale-date").inner_text()    # TODO-SELECTOR
    return {"sale_price": sale_price.strip(), "sale_date": sale_date.strip()}


def get_purchaser_details(page: Page) -> dict:
    """
    IMPORTANT: purchaser, not vendor. Workflow explicitly calls this out —
    click into Purchaser, not Vendor, for owner details.
    """
    page.click("text=Purchaser")  # TODO-SELECTOR: must NOT be "Vendor"
    page.click("text=Details")    # TODO-SELECTOR

    return {
        "first_name": page.locator(".purchaser-first-name").inner_text(),  # TODO-SELECTOR
        "last_name": page.locator(".purchaser-last-name").inner_text(),    # TODO-SELECTOR
        "email": page.locator(".purchaser-email").inner_text(),            # TODO-SELECTOR
        "phone": page.locator(".purchaser-phone").inner_text(),            # TODO-SELECTOR
        "address": page.locator(".purchaser-address").inner_text(),        # TODO-SELECTOR
    }
