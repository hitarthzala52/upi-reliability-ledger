# UPI Reliability Ledger

> **Status:** Work in progress (building step by step)

## The Problem
India's Unified Payments Interface (UPI) processes tens of billions of transactions every month, making even a **1% jump in failed transactions** a massive hidden cost in lost merchant revenue, broken user trust, and unnecessary customer support load.

Public ecosystem dashboards report high-level totals, while bank-wise reliability data is published across separate, monthly tables with inconsistent naming and format quirks. As a result, product and payments teams still struggle to answer three practical questions:

1. **Where are failures actually coming from?** Are declines driven by **Technical Declines (TD)**—bank downtime, switch timeouts, and infrastructure bottlenecks—or **Business Declines (BD)** like insufficient funds, wrong PINs, and daily limits?
2. **Who is breaching industry benchmarks?** Which remitter banks consistently miss NPCI reliability thresholds (e.g., **TD < 1%** and **BD < 5%**), and are those misses one-off spikes or chronic systemic issues?
3. **What is the real ecosystem impact?** How much transaction volume and value is exposed to unreliable banking corridors month over month, and how much of total UPI volume do the top banks actually represent?

## Architecture
To mirror a real production analytics stack, raw public data is staged in a transactional source database before moving into an analytical warehouse for transformation and BI:

`Raw CSV/Parquet (NPCI / IndiaSets)` → **Postgres (Simulated OLTP Source)** → `Extract & Load` → **DuckDB (OLAP Warehouse)** → **dbt Core (`staging` → `intermediate` → `marts`)** → **Power BI**

*(Note: In production, Postgres would run the live payment switch/application; here it serves as a simulated upstream OLTP source to cleanly separate transactional storage from analytical workloads.)*

## Data Sources
1. **Ecosystem Monthly Totals** — NPCI / IndiaSets (`ds_npci_upi_monthly_product_stats`) — reconciliation anchor
2. **Bank-Wise Monthly Volume & Declines** — NPCI / IndiaSets (`ds_npci_upi_banks_monthly` / official TD & BD tables)
3. **App-Wise Monthly Volume & Value** — NPCI / IndiaSets (`ds_npci_upi_apps_monthly`) — concentration risk context
4. **Live Members Directory** — NPCI UPI Live Members (static current snapshot)
5. **SLA Benchmarks** — NPCI Circular OC-149 / OC-149A reference (`TD < 1%`, `BD < 5%`)

## Build Progress
- [x] **Step 1:** Initialize repository, define problem statement, and finalize raw data sources
- [ ] **Step 2:** Stand up Postgres (simulated OLTP source), create source schema, and load raw files
- [ ] **Step 3:** Extract & load from Postgres into DuckDB (OLAP warehouse)
- [ ] **Step 4:** Build dbt Core models (`staging` → `intermediate` → `marts`) and data quality tests
- [ ] **Step 5:** Add CI checks (GitHub Actions) and reconciliation verification
- [ ] **Step 6:** Build Power BI executive dashboard & 1-page `EXECUTIVE_MEMO.md`

## Data Quirks & Notes
*(Will be logged as each dataset is inspected and loaded.)*
