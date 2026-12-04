# GlobalMart Datasets

All sample data in this repository is synthetic and intended for education and testing.

## Planned entities

| Entity | Example attributes |
|---|---|
| customers | customer_id, name, email, city, signup_date, segment |
| products | product_id, product_name, category, brand, unit_price |
| stores | store_id, store_name, city, region |
| suppliers | supplier_id, supplier_name, country |
| orders | order_id, customer_id, order_timestamp, status, channel |
| order_items | order_item_id, order_id, product_id, quantity, unit_price |
| payments | payment_id, order_id, payment_method, amount, payment_status |
| inventory | snapshot_timestamp, store_id, product_id, available_quantity |
| shipments | shipment_id, order_id, carrier, shipment_status, delivered_timestamp |

## Data principles

- Never use real personal or customer data.
- Make generation deterministic when a seed is supplied.
- Document schema, volume, nullability, and relationships.
- Include both valid and intentionally invalid records for quality exercises.
- Keep generated data small by default and allow controlled scaling.

Generators will be introduced with the foundational data-engineering chapters.
