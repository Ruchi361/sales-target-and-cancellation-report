-- name: By month
WITH s AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month,
        SUM(qty * price) AS ordered_value,
        SUM(CASE WHEN status = 'Cancelled' THEN qty * price ELSE 0 END) AS cancelled_value,
        SUM(CASE WHEN status = 'Returned' THEN qty * price ELSE 0 END) AS returned_value,
        SUM(CASE WHEN status = 'Delivered' THEN qty ELSE 0 END) AS net_units
    FROM orders
    GROUP BY 1
),
t AS (
    SELECT month, SUM(target_units) AS target_units FROM targets GROUP BY 1
)
SELECT
    s.month,
    t.target_units,
    s.net_units,
    s.net_units / t.target_units AS achieved_pct,
    s.ordered_value,
    s.cancelled_value,
    s.returned_value,
    s.ordered_value - s.cancelled_value - s.returned_value AS net_value,
    s.cancelled_value / s.ordered_value AS cancel_pct,
    s.returned_value / s.ordered_value AS return_pct
FROM s
JOIN t ON t.month = s.month
ORDER BY s.month;

-- name: By channel
WITH s AS (
    SELECT
        channel,
        SUM(CASE WHEN status = 'Delivered' THEN qty ELSE 0 END) AS net_units,
        SUM(qty * price) AS ordered_value,
        SUM(CASE WHEN status = 'Cancelled' THEN qty * price ELSE 0 END) AS cancelled_value,
        SUM(CASE WHEN status = 'Cancelled' AND order_date < '2025-05-01' THEN qty * price ELSE 0 END)
            / SUM(CASE WHEN order_date < '2025-05-01' THEN qty * price ELSE 0 END) AS cancel_pct_jan_to_apr,
        SUM(CASE WHEN status = 'Cancelled' AND order_date >= '2025-05-01' THEN qty * price ELSE 0 END)
            / SUM(CASE WHEN order_date >= '2025-05-01' THEN qty * price ELSE 0 END) AS cancel_pct_may_to_jun
    FROM orders
    GROUP BY 1
),
t AS (
    SELECT channel, SUM(target_units) AS target_units FROM targets GROUP BY 1
)
SELECT
    s.channel, t.target_units, s.net_units, s.net_units / t.target_units AS achieved_pct,
    s.ordered_value, s.cancelled_value, s.cancel_pct_jan_to_apr, s.cancel_pct_may_to_jun
FROM s
JOIN t ON t.channel = s.channel
ORDER BY s.cancelled_value DESC;

-- name: By product
WITH s AS (
    SELECT
        product,
        SUM(CASE WHEN status = 'Delivered' THEN qty ELSE 0 END) AS net_units,
        SUM(CASE WHEN status = 'Cancelled' THEN qty * price ELSE 0 END) AS cancelled_value,
        SUM(CASE WHEN status = 'Cancelled' THEN qty * price ELSE 0 END) / SUM(qty * price) AS cancel_pct
    FROM orders
    GROUP BY 1
),
t AS (
    SELECT product, SUM(target_units) AS target_units FROM targets GROUP BY 1
)
SELECT
    s.product, t.target_units, s.net_units, s.net_units / t.target_units AS achieved_pct,
    s.cancelled_value, s.cancel_pct,
    RANK() OVER (ORDER BY s.net_units / t.target_units) AS review_order
FROM s
JOIN t ON t.product = s.product
ORDER BY review_order;

-- name: Cancel reasons
SELECT
    channel,
    reason,
    COUNT(*) AS orders,
    SUM(qty * price) AS cancelled_value,
    SUM(qty * price) / SUM(SUM(qty * price)) OVER (PARTITION BY channel) AS share_pct
FROM orders
WHERE status = 'Cancelled' AND order_date >= '2025-05-01'
GROUP BY 1, 2
ORDER BY 1, 4 DESC;
