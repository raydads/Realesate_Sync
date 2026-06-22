"""
CLI entrypoint.

    python main.py --test        # only rows marked TestRow=TRUE (e.g. 2 Kenneth Street)
    python main.py                # every row with Status != success
    python main.py --row 5        # just Excel row 5 (re-run a failure)
"""
import argparse
from src import excel_io
from src.orchestrator import run_property


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run only rows marked TestRow")
    parser.add_argument("--row", type=int, default=None, help="Run a single Excel row number")
    args = parser.parse_args()

    rows = excel_io.load_rows(only_test=args.test, only_row=args.row)
    if not rows:
        print("No matching rows found in data/properties.xlsx")
        return

    for row in rows:
        if not args.row and not args.test and row.status == "success":
            continue
        print(f"\n--- Running: {row.address} (row {row.excel_row}) ---")
        ok, last_step = run_property(row)
        print(f"{'DONE' if ok else 'FAILED'} at: {last_step}")


if __name__ == "__main__":
    main()
