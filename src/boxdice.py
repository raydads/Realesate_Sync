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
    """Box+Dice: search property by address, open it."""
    page.click("text=Search")  # TODO-SELECTOR: search box trigger
    page.fill("input[name='search']", address)  # TODO-SELECTOR
    page.keyboard.press("Enter")
    page.click(f"text={address}")  # TODO-SELECTOR: result row matching address
    page.wait_for_load_state("networkidle")


def download_photos(page: Page, address: str) -> Path:
    """
    Click the photo box on the property, select all, download zip,
    unpack it into data/downloads/<address>/ and return that folder path
    so leadingagents.upload_photos() can use it.
    """
    page.click("[data-section='photos']")  # TODO-SELECTOR: photo box on property page
    page.click("text=Select All")  # TODO-SELECTOR

    with page.expect_download() as download_info:
        page.click("text=Download")  # TODO-SELECTOR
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
    """Scroll to advertising copy section, return the body text to paste
    into Leading Agents' marketing description."""
    page.click("text=Advertising Copy")  # TODO-SELECTOR
    body_locator = page.locator(".advertising-copy-body")  # TODO-SELECTOR
    return body_locator.inner_text()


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
