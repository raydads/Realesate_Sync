# Real Estate Sync — Box+Dice → Leading Agents

Automates copying a listing (photos, floor plan, marketing copy, owner/contact,
sale details) from **Box+Dice** to **Leading Agents**, driven by a row in
`data/properties.xlsx`.

## Why this design

Neither platform has an API, so this drives the real browser UI with
Playwright. That means two things matter more than usual:

1. **Selectors will break** when either site updates its frontend. Every
   click/fill in `src/boxdice.py` and `src/leadingagents.py` is isolated into
   its own small function, so a break only costs you one function fix, not a
   rewrite.
2. **Sessions persist.** You log in manually ONE time per platform (headed
   browser pops up, you log in, press Enter in the terminal). After that,
   Playwright reuses the saved cookies (`auth/boxdice_state.json` and
   `auth/leadingagents_state.json`) so the script never has to handle
   login/2FA itself.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
cp data/properties.template.xlsx data/properties.xlsx   # your real working copy, gitignored
```

`data/properties.xlsx` and `auth/*.json` are gitignored on purpose — the
first will contain real owner names/emails/phone numbers, the second holds
live login session cookies. Never commit either.

## First-time login (run once per platform, or whenever a session expires)

```bash
python -m src.auth_setup boxdice
python -m src.auth_setup leadingagents
```

This opens a real browser window, you log in by hand, then press Enter in
the terminal — it saves the session for future headless/headed runs.

## Filling in the real selectors

I scaffolded every UI step but I can't see the actual Box+Dice / Leading
Agents DOM, so every `page.click(...)` / `page.fill(...)` is marked:

```python
# TODO-SELECTOR: replace with real selector
```

Fastest way to get the real ones — Playwright's recorder does this for you:

```bash
playwright codegen https://your-boxdice-login-url.com
```

Click through the exact step (e.g. "search property → click photo box →
select all → download zip") in the recorder window. It generates the working
Python selector for every click. Paste that selector into the matching
`TODO-SELECTOR` line. Repeat per step. This is the main remaining work —
the orchestration, retry logic, Excel status tracking, and zip handling
around it are already built.

Alternatively, send me a screenshot or the page's HTML for a given screen
(e.g. "the Manage Photos modal") and I'll write the exact selector for you.

## Running

```bash
python main.py --test            # runs only the row(s) marked "Kenneth Street" test
python main.py                   # runs every row in data/properties.xlsx with status = pending
python main.py --row 5           # re-run a single row by Excel row number
```

## Project layout

```
realestate_sync/
  config/settings.py       # URLs, file paths, timeouts — edit these first
  data/properties.xlsx     # your input sheet (one row per property)
  auth/                    # saved login sessions (gitignored, contains cookies)
  src/
    auth_setup.py          # one-time manual login capture
    excel_io.py            # read rows, write status back per step
    boxdice.py             # all Box+Dice page actions
    leadingagents.py       # all Leading Agents page actions
    orchestrator.py        # runs one property end-to-end, step by step
  main.py                  # CLI entrypoint
```

## Status tracking

`properties.xlsx` gets a `Status` and `LastStep` column written back after
every run, e.g. `FAILED — owner_add: timeout waiting for #contact-save`.
That tells you exactly which function to go fix, and `--row N` lets you
resume just that property without redoing photos/marketing/etc.
