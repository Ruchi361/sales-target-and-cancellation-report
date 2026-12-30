"""Runs sql/report.sql and saves each result as a sheet in one Excel report.

python build_report.py
"""
import re

import duckdb
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

con = duckdb.connect()
con.execute("CREATE TABLE orders AS SELECT * FROM read_csv('data/orders.csv')")
con.execute("CREATE TABLE targets AS SELECT * FROM read_csv('data/targets.csv')")

# stop if the data would give a wrong report
duplicates = con.execute("SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders").fetchone()[0]
no_target = con.execute("""
    SELECT COUNT(*) FROM orders o
    LEFT JOIN targets t ON t.month = DATE_TRUNC('month', o.order_date) AND t.channel = o.channel AND t.product = o.product
    WHERE t.target_units IS NULL
""").fetchone()[0]
if duplicates or no_target:
    raise SystemExit(f"Stopped: {duplicates} duplicate orders, {no_target} orders without a target")

parts = re.split(r"-- name: (.+)\n", open("sql/report.sql").read())
book = Workbook()
book.remove(book.active)
for name, query in zip(parts[1::2], parts[2::2]):
    data = con.execute(query).df()
    sheet = book.create_sheet(name)
    sheet.append([c.replace("_", " ").capitalize() for c in data.columns])
    for row in data.itertuples(index=False):
        sheet.append([v.date() if hasattr(v, "date") else v for v in row])
    for i, column in enumerate(data.columns, 1):
        letter = get_column_letter(i)
        sheet.column_dimensions[letter].width = max(14, len(column) + 3)
        sheet[f"{letter}1"].font = Font(bold=True, color="FFFFFF")
        sheet[f"{letter}1"].fill = PatternFill("solid", fgColor="2F5D50")
        for cell in sheet[letter][1:]:
            if "pct" in column:
                cell.number_format = "0.0%"
            elif column == "month":
                cell.number_format = "mmm-yyyy"
            elif column not in ("channel", "product", "reason"):
                cell.number_format = "#,##0"
    sheet.freeze_panes = "B2"
book.save("output/sales_report.xlsx")
print("Saved output/sales_report.xlsx")
