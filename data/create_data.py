# Creates made-up orders and monthly targets, January to June 2025
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(17)
here = Path(__file__).parent
prices = {"Rolled Oats": 160, "Peanut Butter": 340, "Green Tea": 250, "Trail Mix": 480, "Protein Bar": 120, "Sesame Oil": 420, "Pasta": 180, "Filter Coffee": 390}
channels = {"Marketplace A": 1.0, "Marketplace B": 0.7, "Own Website": 0.4}
reasons = {"Marketplace A": (["Out of stock", "Customer cancelled", "Late dispatch"], [0.35, 0.45, 0.20]),
           "Marketplace B": (["Out of stock", "Customer cancelled", "Late dispatch"], [0.25, 0.30, 0.45]),
           "Own Website": (["Out of stock", "Customer cancelled", "Late dispatch"], [0.20, 0.70, 0.10])}
orders, targets, n = [], [], 100000
for product, price in prices.items():
    for channel, share in channels.items():
        base = rng.uniform(1.6, 4.2) * share
        for month in pd.date_range("2025-01-01", "2025-06-01", freq="MS"):
            targets.append((month.date(), channel, product, int(base * month.days_in_month * 1.5 * rng.uniform(0.92, 1.12))))
        for day in pd.date_range("2025-01-01", "2025-06-30"):
            for _ in range(rng.poisson(base)):
                n += 1
                cancel = 0.06 + (0.10 if channel == "Marketplace B" and day.month >= 5 else 0) + (0.04 if product == "Sesame Oil" else 0)
                p, status, reason = rng.random(), "Delivered", ""
                if p < cancel:
                    status, reason = "Cancelled", rng.choice(reasons[channel][0], p=reasons[channel][1])
                    if channel == "Marketplace B" and day.month >= 5 and rng.random() < 0.7:
                        reason = "Late dispatch"
                elif p < cancel + 0.045:
                    status, reason = "Returned", rng.choice(["Damaged", "Wrong item", "Not needed"], p=[0.5, 0.2, 0.3])
                orders.append((n, day.date(), channel, product, int(rng.choice([1, 2, 3], p=[0.6, 0.3, 0.1])), price, status, reason))
pd.DataFrame(orders, columns=["order_id", "order_date", "channel", "product", "qty", "price", "status", "reason"]).to_csv(here / "orders.csv", index=False)
pd.DataFrame(targets, columns=["month", "channel", "product", "target_units"]).to_csv(here / "targets.csv", index=False)
