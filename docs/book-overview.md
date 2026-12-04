# Book and Companion Overview

## Purpose

This repository accompanies **Databricks: A Practical Guide by Example** by Satya Sekhar Das Mandal. It is a practical implementation companion: readers should be able to move from explanation to a working example, inspect the result, and extend it.

## Audience

- Data engineers learning Databricks, Spark, and Delta Lake.
- Analytics engineers building governed data products.
- Architects evaluating lakehouse patterns.
- Practitioners modernising batch, streaming, and AI data platforms.

## Teaching pattern

Each chapter should follow a repeatable structure:

1. Business or engineering problem.
2. Concepts and architecture.
3. Design choices and trade-offs.
4. Step-by-step implementation.
5. Validation and expected output.
6. Common failure modes and troubleshooting.
7. Hands-on exercise and extension challenge.

## Continuous case study: GlobalMart

GlobalMart is a fictional, multi-channel retailer. Its synthetic data domain includes customers, products, stores, suppliers, orders, order items, payments, inventory, shipments, and customer activity. The same domain will support ingestion, transformation, quality, analytics, streaming, and AI scenarios.

## Portability

The core examples should focus on Databricks, Spark, Delta Lake, and open data formats. Cloud-specific services are isolated in clearly labelled implementation paths, with notes for equivalent patterns on other clouds where useful.
