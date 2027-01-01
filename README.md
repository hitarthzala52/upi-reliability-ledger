<div align="center">

# UPI Reliability Ledger

**End-to-End Analytics Engineering Pipeline & Executive Reliability Monitoring for India's UPI Ecosystem**

![Status](<https://img.shields.io/badge/Status-In%20Progress%20(Staging%20Built%20%E2%9C%85)-yellow?style=flat-square>)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Source%20OLTP-336791?style=flat-square&logo=postgresql&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-OLAP%20Warehouse-FFF000?style=flat-square&logo=duckdb&logoColor=black)
![dbt](https://img.shields.io/badge/dbt%20Core-Transformations-FF694B?style=flat-square&logo=dbt&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Executive%20BI-F2C811?style=flat-square&logo=powerbi&logoColor=black)

_Tracking **59 months** of ecosystem volume, app concentration, and remitter-bank decline economics across **Jan 2022 – Nov 2026**._

</div>

---

## Executive Summary

India's Unified Payments Interface (UPI) processes tens of billions of transactions every month. At that scale, even a **1% spike in failed transactions** translates into massive lost merchant revenue, degraded customer trust, and avoidable support load.

This project builds a production-style analytics pipeline to unify fragmented public NPCI/IndiaSets datasets into a single, reconciled **reliability ledger**—answering three core questions for product and payments teams:

1. **Failure Root Cause:** Are declines driven by **Technical Declines (TD)** _(bank downtime, switch timeouts)_ or **Business Declines (BD)** _(insufficient funds, wrong PIN, limits)_?
2. **SLA Breach Tracking:** Which remitter banks consistently breach industry benchmarks (**TD < 1%**, **BD < 5%**), and which spikes are one-off anomalies vs. chronic bottlenecks?
3. **Ecosystem Exposure:** How much transaction volume and value is concentrated across top apps and exposed to unreliable banking corridors month over month?

---

## Architecture

To mirror a real-world FinTech analytics stack, raw public data is staged in a transactional source database before extracting into a columnar OLAP warehouse for transformation, testing, and BI:

```mermaid
flowchart LR
    A[Raw CSVs<br/>NPCI / IndiaSets] --> B[(PostgreSQL<br/>Simulated OLTP<br/>upi_source.raw_npci)]
    B -->|Extract & Load| C[(DuckDB<br/>OLAP Warehouse)]
    C --> D[dbt Core<br/>staging → intermediate → marts]
    D --> E[Data Quality Tests<br/>& Reconciliation]
    E --> F[Power BI<br/>Executive Dashboard]
```
