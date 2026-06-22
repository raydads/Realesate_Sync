"""
Leading Agents page actions. Mirrors the Box+Dice module: one function per
workflow step, TODO-SELECTOR markers where real selectors are needed.
"""
from pathlib import Path
from playwright.sync_api import Page

from config.settings import (
    DEFAULT_CONSULTANT, BUILDING_AMENITY_DEFAULT, POST_PUBLISH_WAIT_MS,
)


def find_property(page: Page, address: str):
    """Find property by address, click into it, go to Edit."""
    page.click("text=Search")  # TODO-SELECTOR
    page.fill("input[name='property-search']", address)  # TODO-SELECTOR
    page.keyboard.press("Enter")
    page.click(f"text={address}")  # TODO-SELECTOR
    page.click("text=Edit")  # TODO-SELECTOR


def open_media_manage_photos(page: Page):
    """From Edit, go to Media → Manage Photos."""
    page.click("text=Media")  # TODO-SELECTOR
    page.click("text=Manage Photos")  # TODO-SELECTOR


def upload_all_photos(page: Page, photos_dir: Path):
    """Upload every file in photos_dir (the unzipped Box+Dice folder)."""
    file_paths = [str(p) for p in photos_dir.iterdir() if p.is_file()]
    page.set_input_files("input[type='file']", file_paths)  # TODO-SELECTOR
    page.click("text=Upload All")  # TODO-SELECTOR
    page.wait_for_selector("text=Upload complete")  # TODO-SELECTOR


def save_listing_and_continue(page: Page):
    page.click("text=Save Listing & Continue")  # TODO-SELECTOR


def add_floor_plan(page: Page, floor_plan_path: Path):
    """Back on Edit → Media, drop in the floor plan file."""
    page.click("text=Media")  # TODO-SELECTOR
    page.set_input_files("input[data-type='floorplan']", str(floor_plan_path))  # TODO-SELECTOR


def update_marketing(page: Page, description: str):
    """Go to Marketing tab (still within Edit Listing), paste the
    Box+Dice advertising copy, select Wifi as a building amenity."""
    page.click("text=Marketing")  # TODO-SELECTOR
    page.fill("textarea[name='description']", description)  # TODO-SELECTOR
    page.check(f"input[type='checkbox'][value='{BUILDING_AMENITY_DEFAULT}']")  # TODO-SELECTOR
    page.click("text=Save")  # TODO-SELECTOR


def publish_listing(page: Page):
    page.click("text=Publishing")  # TODO-SELECTOR
    page.click("text=Upload to Leading Agents")  # TODO-SELECTOR
    page.click("text=Publish Now")  # TODO-SELECTOR


def add_owner_contact(page: Page, purchaser: dict):
    """
    Go to Contacts → Add (or directly from the property page).
    Cross-checked against Box+Dice purchaser details by the orchestrator
    before this is called. Owner address = purchaser's Box+Dice address.
    Ticks both email and SMS permission checkboxes per workflow.
    """
    page.click("text=Contacts")  # TODO-SELECTOR
    page.click("text=Add")  # TODO-SELECTOR

    page.fill("input[name='first_name']", purchaser["first_name"])  # TODO-SELECTOR
    page.fill("input[name='last_name']", purchaser["last_name"])    # TODO-SELECTOR
    page.fill("input[name='email']", purchaser["email"])            # TODO-SELECTOR
    page.fill("input[name='phone']", purchaser["phone"])            # TODO-SELECTOR
    page.fill("input[name='address']", purchaser["address"])        # TODO-SELECTOR

    page.check("input[name='permit_email']")  # TODO-SELECTOR
    page.check("input[name='permit_sms']")    # TODO-SELECTOR

    page.click("text=Save")  # TODO-SELECTOR


def add_transaction_listing(page: Page, consultant: str = DEFAULT_CONSULTANT):
    """Transaction Updates → Add Listing → Proceed → set consultant → Save."""
    page.click("text=Transaction Updates")  # TODO-SELECTOR
    page.click("text=Add Listing")  # TODO-SELECTOR
    page.click("text=Proceed")  # TODO-SELECTOR

    page.click("text=Consultants")  # TODO-SELECTOR
    page.click(f"text={consultant}")  # TODO-SELECTOR
    page.click("text=Save")  # TODO-SELECTOR


def mark_sold(page: Page, sale_date: str, sale_price: str):
    """
    Run only after the listing is confirmed live (orchestrator waits
    POST_PUBLISH_WAIT_MS first). Sets sold date + price (cross-referenced
    against Box+Dice by the orchestrator) and republishes. Listing type
    is auto-set to Sale by the platform per the workflow notes.
    """
    page.wait_for_timeout(POST_PUBLISH_WAIT_MS)

    page.click("text=Transaction Updates")  # TODO-SELECTOR
    page.click("text=Sold")  # TODO-SELECTOR
    page.fill("input[name='sale_date']", sale_date)    # TODO-SELECTOR
    page.fill("input[name='sale_price']", sale_price)  # TODO-SELECTOR

    page.click("text=Publish")  # TODO-SELECTOR
    page.click("text=Update Public Site")  # TODO-SELECTOR
