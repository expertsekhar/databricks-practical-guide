# Chapter 15 Exercises — Feature Engineering and Feature Store

Use the GlobalMart retail scenario. Unless an exercise says otherwise, assume the prediction is made at timestamp T and the target is whether a customer places an order in the next 30 days.

## Exercise 1 — Design a feature contract
Design contracts for:
- completed orders in the previous 90 days;
- spend in the previous 90 days;
- days since the last completed order;
- number of distinct product categories purchased in the previous 180 days.

For each feature, specify its business definition, primary key, data type, lookback window, event-time rule, refresh cadence, owner, quality checks and sensitivity classification.

**Expected outcome:** a feature register that another team can implement without guessing at semantics.

## Exercise 2 — Engineer customer features
Using the Silver orders table, calculate the four features above. Exclude cancelled and refunded orders according to an explicit business rule. Explain how you handle returns, duplicate events, missing customer IDs and timezone boundaries.

**Validation:** reconcile aggregate spend to an independently calculated SQL result and test a customer with no qualifying orders.

## Exercise 3 — Detect temporal leakage
A training dataset contains the fields last_order_ts, total_spend, orders_next_month and customer_status. The label is whether the customer orders in the 30 days after T.

1. Identify which columns can leak future information and under what conditions.
2. Write a point-in-time join that selects the latest feature snapshot at or before T.
3. Explain why a random train/test split can overstate performance for a changing customer population.
4. Propose a chronological validation strategy.

**Expected outcome:** a leakage review with a reproducible point-in-time dataset.

## Exercise 4 — Unity Catalog feature table
Using the current Databricks Feature Engineering API supported by your workspace:
1. Create a governed feature table with customer key and documented feature metadata.
2. Register a time-series feature table where supported.
3. Construct a training set using a feature lookup and observation timestamp.
4. Log a model with feature lookup metadata if supported by your installed client.
5. Record the client/runtime version and permissions required.

Do not assume a legacy Feature Store API is interchangeable with the current Feature Engineering API.

## Exercise 5 — Offline and online architecture
Design a feature-serving architecture for two consumers:
- a nightly batch campaign scoring job;
- a low-latency checkout recommendation service.

Show the offline Delta feature source, online synchronization/serving layer, model endpoint, identities, network boundaries, freshness controls and failure behaviour. Identify which features can tolerate daily refresh and which need near-real-time updates.

## Exercise 6 — Monitoring and SLOs
Define measurable service-level objectives for:
- feature freshness;
- feature computation success;
- null-key and null-value rates;
- online synchronization lag;
- training-serving parity;
- distribution drift.

For each metric, define the measurement, threshold, alert destination, owner and remediation playbook.

## Exercise 7 — Reproducibility and governance
Explain how you would reproduce a model training dataset six months later after source data has changed. Include Delta version/snapshot strategy, feature-definition version, label-window definition, model version, access controls, retention and deletion obligations.

## Suggested solutions and discussion points
- A feature contract must define event-time semantics and a stable key, not merely a column name.
- Features for a prediction at T must not use events after T. Labels may use the outcome window after T, but must remain separate from feature calculations.
- Point-in-time joins should select the latest eligible feature record per entity and observation timestamp.
- Time-based validation is generally more representative when behaviour, products or policies evolve over time.
- Online serving is a distinct operational capability; it requires supported infrastructure, synchronization and endpoint security.
- Reproducibility requires retaining or identifying source snapshots and feature logic, not just the final model binary.
