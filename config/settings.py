"""
Central config. Edit the URLs once you confirm them — everything else
imports from here so there's a single source of truth.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- URLs (confirm/replace with your actual login + dashboard URLs) ---
BOXDICE_LOGIN_URL = "https://boxdice.com.au/login"          # TODO: confirm
LEADINGAGENTS_LOGIN_URL = "https://leadingagents.com.au/login"  # TODO: confirm

# --- Storage paths ---
AUTH_DIR = ROOT / "auth"
BOXDICE_STATE_FILE = AUTH_DIR / "boxdice_state.json"
LEADINGAGENTS_STATE_FILE = AUTH_DIR / "leadingagents_state.json"

DOWNLOAD_DIR = ROOT / "data" / "downloads"   # zips land here, get unpacked per-property
PROPERTIES_XLSX = ROOT / "data" / "properties.xlsx"

# --- Behaviour ---
HEADLESS = False        # keep False while selectors are still being built/debugged
DEFAULT_TIMEOUT_MS = 15_000
POST_PUBLISH_WAIT_MS = 20_000   # workflow note: "once on site, wait 20 seconds" before marking sold

# --- Fixed business rules from the workflow ---
DEFAULT_CONSULTANT = "Tavis Standen"
BUILDING_AMENITY_DEFAULT = "Wifi"
LISTING_TYPE_DEFAULT = "Sale"   # auto-set, per workflow notes
PERMIT_EMAIL_SMS_DEFAULT = True  # tick both boxes for owner contact permissions

for d in (AUTH_DIR, DOWNLOAD_DIR, PROPERTIES_XLSX.parent):
    d.mkdir(parents=True, exist_ok=True)
