# Sales Target and Cancellation Report

A monthly Excel report made with one command. It compares delivered units with the target and shows how much sales value was lost to cancellations and returns.

```
pip install duckdb pandas openpyxl
python build_report.py
```

Output: [`output/sales_report.xlsx`](output/sales_report.xlsx) with four sheets: by month, by channel, by product and cancel reasons.

## What the report shows

| Month | Target units | Delivered units | Achieved | Cancelled |
|---|---|---|---|---|
| Mar 2025 | 2,451 | 2,196 | 89.6% | 6.8% |
| Apr 2025 | 2,354 | 2,048 | 87.0% | 6.6% |
| May 2025 | 2,469 | 1,991 | 80.6% | 9.3% |
| Jun 2025 | 2,405 | 1,981 | 82.4% | 9.2% |

- Target achievement dropped in May, the same month cancellations went up
- The increase came from one channel. **Marketplace B went from 6.8% to 15.2% cancelled**, the other two stayed about the same
- In May and June, 84% of the cancelled value in Marketplace B was because of **late dispatch**
- From January to June, cancellations cost Rs 3.09 lakh, or 7.7% of the ordered value

**Suggestion:** check the dispatch time for Marketplace B orders. Sesame Oil also needs a look, because it has the lowest target achievement (79.5%) and the highest cancellation rate (9.9%).

## Files

- `build_report.py` - checks the data, runs the SQL and makes the Excel file
- `sql/report.sql` - four queries
- `data/` - 9,350 orders and monthly targets (made up), with the script that creates them

See [DOCUMENTATION.md](DOCUMENTATION.md) for columns and rules.
