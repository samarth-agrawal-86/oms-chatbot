Tables you can query (FAKE placeholders for development; replace with the real Sterling tables from the schema documents):

- ORDERS(order_no, status, order_date, ship_node) - one row per order. order_date is YYYY-MM-DD.
- ORDER_LINES(order_no, line_no, item_id, qty, status) - one row per order line.
- SHIPMENTS(shipment_no, order_no, ship_node, shipped_at) - one row per shipment. shipped_at is YYYY-MM-DD.

Order status values: Created, Scheduled, Shipped, Cancelled.
