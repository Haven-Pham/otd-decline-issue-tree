# Why Did On-Time Delivery Fall? A MECE Metric Tree and Issue Tree for a Manufacturing Supply Chain

![Animated illustration: On-time delivery falls, issue tree, priorities](https://raw.githubusercontent.com/Haven-Pham/Haven-Pham/main/assets/scenes/otd-decline-issue-tree.svg)

[![Tree validation](https://github.com/Haven-Pham/otd-decline-issue-tree/actions/workflows/ci.yml/badge.svg)](https://github.com/Haven-Pham/otd-decline-issue-tree/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)

## Overview

This case study structures a delivery-performance problem before any root-cause data are collected. It shows how a
metric tree and an issue tree keep an investigation **mutually exclusive and collectively exhaustive (MECE)**: every
late order is counted exactly once, every hypothesis is tied to the data that would confirm or reject it, and the
team investigates in priority order instead of guessing.

The scenario is illustrative. It describes an electronic-components plant in Vietnam that ships to international
customers through the chain *order intake → material purchasing and receiving → production → warehouse and dispatch
→ transportation → customer receipt*.

## 1. Define the Problem

**Problem statement.** On-time delivery (OTD) fell from **96% in July to 84% in August**, a drop of 12 percentage
points, while the number of orders due stayed at 1,000 per month. Late orders rose from 40 to 160.

| Metric | July | August | Change |
|---|---:|---:|---:|
| Orders due | 1,000 | 1,000 | 0 |
| Delivered on time | 960 | 840 | −120 |
| Delivered late | 40 | 160 | +120 |
| OTD | 96% | 84% | −12 pp |

**Definition and scope.** The unit of analysis is a customer order line. OTD = order lines received by the customer
on or before the committed date ÷ order lines due × 100%. All order lines in the period have a final delivery
outcome on the cut-off date, each is counted once, and both months use the same measurement rule.

## 2. Metric Tree: Decompose the Number

At metric level only arithmetic relationships are allowed. No qualitative hypothesis enters a sum. August:
OTD = 840 / 1,000 = 84%, and orders due = 840 on time + 160 late.

```mermaid
flowchart TD
    OTD["On-time delivery (OTD) = 84%<br/>840 on time / 1,000 due"]
    NUM["Numerator: on time = 840<br/>each order line counted once"]
    DEN["Denominator: due = 1,000<br/>840 on time + 160 late"]
    LATE["Late orders = 160<br/>classified by FIRST stage that missed its plan"]
    P["Procurement / receiving<br/>55"]
    M["Production<br/>65"]
    W["Warehouse and dispatch<br/>25"]
    T["Transportation<br/>10"]
    U["Unknown<br/>5"]
    OTD --> NUM
    OTD --> DEN
    DEN --> LATE
    LATE --> P
    LATE --> M
    LATE --> W
    LATE --> T
    LATE --> U
```

| First stage to miss its planned milestone | Late orders | Share |
|---|---:|---:|
| Procurement / material receiving | 55 | 34.4% |
| Production | 65 | 40.6% |
| Warehouse and dispatch | 25 | 15.6% |
| Transportation | 10 | 6.3% |
| Unknown (not yet classified) | 5 | 3.1% |
| **Total** | **160** | **100.0%** |

**Classification rule.** Each late order line is assigned to the **first** stage that missed its planned milestone,
so it belongs to exactly one branch. Check: 55 + 65 + 25 + 10 + 5 = 160.

Two cautions keep the table honest:

- An order that was late in procurement by two days and then in production by one day counts once, under
  procurement. This does not mean production was on time.
- The five *Unknown* orders were confirmed late, but their event timestamps are incomplete. They are not orders
  that were late at no stage.

Production and procurement are where 120 of the 160 late orders (75%) **first** fell behind. That is a location, not
yet a root cause.

## 3. Issue Tree: Turn Locations into Testable Hypotheses

**Key question:** *Why did 160 August order lines reach the customer after the committed date?* Level 1 follows the
first-delayed stage. Each level-2 branch is a hypothesis to test, not a conclusion.

```mermaid
flowchart LR
    ROOT["160 order lines received<br/>after the committed date"]
    ROOT --> A["Procurement / receiving<br/>55"]
    ROOT --> B["Production<br/>65"]
    ROOT --> C["Warehouse and dispatch<br/>25"]
    ROOT --> D["Transportation<br/>10"]
    ROOT --> E["Unknown<br/>5"]
    A --> H1["H1 Supplier delivered material<br/>after it was needed"]
    A --> H2["H2 Material arrived on time but<br/>inspection or release was slow"]
    B --> H3["H3 Machine downtime<br/>reduced capacity"]
    B --> H4["H4 Rework, scrap or schedule<br/>changes delayed completion"]
    C --> H5["H5 Picking and packing<br/>exceeded standard time"]
    C --> H6["H6 Documents or dispatch<br/>schedule completed late"]
    D --> H7["H7 Carrier collected<br/>after schedule"]
    D --> H8["H8 Actual transit time<br/>exceeded plan"]
    E --> H9["H9 Missing event timestamps<br/>prevent classification"]
```

| Branch | Hypotheses | Evidence needed |
|---|---|---|
| Procurement / receiving (55) | H1 late supplier delivery; H2 slow inspection or release | PO, ASN, promised vs actual receipt, QC release, material-required date |
| Production (65) | H3 machine downtime; H4 rework, scrap or rescheduling | MES, machine logs, planned vs actual finish, downtime, QC and rework records |
| Warehouse and dispatch (25) | H5 slow picking and packing; H6 late documents or dispatch schedule | WMS, packing completion, shipping documents, goods-issue time |
| Transportation (10) | H7 late carrier pick-up; H8 transit longer than planned | Carrier pick-up, ETA, proof of delivery, tracking |
| Unknown (5) | H9 missing or unclassified milestones | Completeness check and ERP/MES/WMS/TMS reconciliation |

## 4. MECE Validation

| Criterion | Rule applied | How it is checked |
|---|---|---|
| Mutually exclusive | Each order line carries one first-delayed-stage label; overlapping cause flags are never added together | Count distinct `order_line_id` per branch; review any record assigned to more than one |
| Collectively exhaustive | Four stages plus *Unknown* cover every late order | 55 + 65 + 25 + 10 + 5 = 160, reconciled with the ERP |
| Same level | Level 1 = stages, level 2 = hypotheses within a stage | "Machine breakdown" is never placed beside "all of procurement" |
| No logical jumps | The metric tree uses equations; the issue tree uses questions and evidence | Never write "OTD = production + late suppliers" |

`scripts/validate_tree.py` runs these arithmetic checks on the CSV files in [`data/`](data/), and the CI workflow runs
it on every push.

## 5. Prioritise and Plan the Tests

Production (65) and procurement / receiving (55) are where 75% of late orders first fell behind. One hypothesis in
each is investigated first. This is a priority for investigation. It does not claim that either hypothesis is true or
that the two explain all 120 orders.

**Priority 1: H3, machine downtime delayed completion.**
Join each `order_line_id` to the production schedule and machine logs. Identify stopped machines, downtime minutes
before the planned finish, the output shortfall and the actual finish date. Compare late production-branch orders
with on-time orders of the same product, line and shift. If downtime came first and explains the time lost, the next
steps are maintenance, spare parts and capacity planning.

**Priority 2: H1, supplier delivered material late.**
Join PO, material and `order_line_id`. Compare promised delivery, actual receipt, QC release and the time the material
was needed on the line. Flag "supplier-caused delay" only when the material belongs to that order and its late receipt
made the schedule impossible. If the material arrived on time but was released late, the investigation moves to
receiving and inspection (H2).

**Decision rules**

| Result | Action |
|---|---|
| H3 confirmed | Preventive maintenance; track downtime by machine, line and shift; update capacity planning |
| H1 confirmed | Track supplier inbound OTD; set alerts for critical materials; tighten PO and ASN coordination |
| Neither confirmed | Test H2, H4 and the remaining branches before proposing any intervention |

## Conclusion

OTD fell by 12 percentage points as late orders rose by 120. The metric tree pins down exactly how the indicator
breaks into its components. The issue tree turns the observed bottlenecks into hypotheses with named evidence. No
root cause is claimed until event data confirm it.

## Repository Structure

```text
otd-decline-issue-tree/
├── data/
│   ├── otd_monthly.csv                  July and August OTD inputs
│   └── late_orders_by_first_stage.csv   August late orders by first delayed stage
├── scripts/validate_tree.py             arithmetic and MECE checks
└── .github/workflows/ci.yml             runs the checks on every push
```

```bash
python scripts/validate_tree.py
```

## Author

Pham Hong Hieu (Haven) · [Portfolio](https://haven-portfolio02.vercel.app) · [LinkedIn](https://www.linkedin.com/in/havenpham) · [GitHub](https://github.com/Haven-Pham)
