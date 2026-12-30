# UPI Reliability Ledger

## The Problem

India's Unified Payments Interface (UPI) processes tens of billions of transactions every month, making even a **1% jump in failed transactions** a massive hidden cost in lost merchant revenue, broken user trust, and unnecessary customer support load.

Public ecosystem dashboards report high-level totals, while bank-wise reliability data is published across separate, monthly tables with inconsistent naming and format quirks. As a result, product and payments teams still struggle to answer three practical questions:

1. **Where are failures actually coming from?** Are declines driven by **Technical Declines (TD)**—bank downtime, switch timeouts, and infrastructure bottlenecks—or **Business Declines (BD)** like insufficient funds, wrong PINs, and daily limits?
2. **Who is breaching industry benchmarks?** Which remitter banks consistently miss NPCI reliability thresholds (e.g., **TD < 1%** and **BD < 5%**), and are those misses one-off spikes or chronic systemic issues?
3. **What is the real ecosystem impact?** How much transaction volume and value is exposed to unreliable banking corridors month over month, and how much of total UPI volume do the top banks actually represent?

## Objective

This project builds an end-to-end **Analytics Engineering & Data Analytics** pipeline over public NPCI UPI data—moving from raw, unstandardized monthly tables to tested, reconciled data models and an executive reliability scorecard that turns raw decline percentages into actionable SLA insights.
