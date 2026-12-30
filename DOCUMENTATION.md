# Documentation

## Business problem

The sales team looks at ordered value, but some orders are cancelled or returned later. The report shows what was really delivered against the target and where the rest was lost.

**Who would use it:** channel managers, for the monthly review.

## Data

**orders.csv** - one row per order

| Column | Meaning |
|---|---|
| order_id | Unique order number |
| order_date | Date the order was placed |
| channel, product | Where and what was sold |
| qty, price | Units and price per unit |
| status | Delivered, Cancelled or Returned |
| reason | Filled only for cancelled and returned orders |

**targets.csv** - target units for each month, channel and product

## Calculations

- Net units = units with status Delivered
- Achieved % = net units ÷ target units
- Net value = ordered value - cancelled value - returned value
- Cancel % = cancelled value ÷ ordered value

Orders and targets are added up separately first and joined after that. Joining them directly would repeat the target for every order and make it too big.

## Checks before the report is made

The script stops if an order number is repeated or an order has no target.

## Assumptions

- Cancellations and returns are counted in the month of the order, not the month they happened. So the latest month can still go up later.
- Cancelled value is counted as lost. Some of those customers may have ordered again.
