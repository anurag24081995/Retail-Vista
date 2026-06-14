# RetailVista — Business Insights & Report Guide

A demo retail analytics solution for **RetailVista**, a fictional multi-channel
retailer (USA, Canada, UK, Germany + Online) selling across five categories.
Three years of data (FY2023–FY2025) power an executive-grade report.

> **Headline numbers (dummy data):** ~**$24.4M** revenue over 3 years across
> **33,333 orders** / **85k order lines**, blended **gross margin ~39%**, growing
> from **$7.1M (2023) → $9.4M (2025)** — roughly **15% CAGR**.

---

## The data model (star schema)

```
                      ┌───────────────┐
                      │   Dim_Date    │  (calendar 2023–2025, Calendar hierarchy)
                      └──────┬────────┘
   ┌────────────┐           │            ┌──────────────┐
   │Dim_Customer│──────┐    │     ┌──────│ Dim_Promotion│
   └────────────┘      │    │     │      └──────────────┘
   ┌────────────┐    ┌─┴────┴─────┴─┐    ┌──────────────┐
   │ Dim_Store  │────│  Fact_Sales  │────│ Dim_Product  │
   └────────────┘    └──────────────┘    └──────┬───────┘
                                                 │ Category
                      ┌──────────────┐    ┌──────┴───────┐
                      │ Fact_Targets │────│ Dim_Category │ (conformed bridge)
                      └──────────────┘    └──────────────┘
```

- **Fact_Sales** — grain = one order line. Seasonality (Q4 ≈ 1.5× spring),
  weekend uplift, promo-driven discounts and a growing online mix are all baked in.
- **Fact_Targets** — monthly revenue targets by Category × Region.
- **Dim_Category** is a *conformed dimension*: one Category slicer filters both
  `Fact_Sales` (via `Dim_Product`) **and** `Fact_Targets`, with no ambiguous paths.
- Hierarchies: `Calendar` (Year▸Quarter▸Month), `Product` (Category▸Subcategory▸Product),
  `Store Geography` (Country▸Region▸City▸Store).

---

## Measures & DAX highlights (36 measures, 7 folders)

| Folder | Examples |
|--------|----------|
| **1 Sales** | Total Sales, Total COGS, Gross Profit, **Gross Margin %**, Discount Rate % |
| **2 Volume** | Order Count (`DISTINCTCOUNT`), **Avg Order Value**, Units per Order |
| **3 Customer** | Active Customers, **New Customers** (first-ever purchase in period), Returning, % New |
| **4 Time Intelligence** | Sales PY (`SAMEPERIODLASTYEAR`), **YoY %**, MoM %, YTD/QTD/MTD, **Rolling 3M Avg**, MAT |
| **5 Targets** | Total Target, **Sales vs Target %** (attainment), Variance, Variance % |
| **6 Scenario** | **Projected Sales / Margin** from What-If levers, Sales Uplift Δ / % |
| **7 Ranking** | Product Rank (`RANKX`), **Product ABC Segment** (A/B/C via cumulative rank) |

**Senior touches**
- **Calculation group `Time Intelligence`** — drop the *Time Calc* slicer on a page
  and any measure (Sales, Gross Profit, Orders…) re-expresses as
  *Current / Prior Year / YTD / Rolling 12M* without writing N×4 measures.
- **What-If parameters** drive scenario maths:
  `Projected Sales = Total Sales × (1 + Price Change) × (1 + Demand Uplift) × (1 − Extra Discount)`
  and COGS scales only with demand — so margin reacts realistically.
- **New-customer logic** uses `ALLEXCEPT` to find each customer's first-ever order
  and tests whether it falls in the selected period.

---

## Page-by-page guide & insights

### 1 · Executive Overview
KPI cards (Total Sales, Gross Margin %, Orders, AOV, YoY %), a revenue-vs-prior-year
trend, sales by category, a city bubble map, channel split, a region-performance
matrix, and Top-8 products.
- **Insight:** Revenue compounds ~15%/yr with a sharp Q4 spike every year.
  Electronics (~43%) and Sports (~21%) lead the mix; the **online channel keeps
  gaining share** (≈33% → 40%).

### 2 · Sales Trends & Targets
Sales-vs-Target KPI, attainment/variance cards, MAT & Rolling-3M cards, a
sales-with-3-month-moving-average line, a gauge, a YoY waterfall, and a
Category × Year matrix. The **Time Calc slicer** (calculation group) reframes the page.
- **Insight:** Attainment is uneven across months — the moving average strips out
  Q4 noise to show the true underlying trend is up and to the right.

### 3 · Product & Category
Top-10 products (TopN filter), a **margin-vs-revenue bubble scatter** (bubble = units),
a subcategory treemap, and a full product table with **Rank** and **ABC class**.
- **Insight:** A handful of "A" products drive the bulk of revenue (classic ABC /
  Pareto). Some high-revenue lines run **below-average margin** — visible top-right
  vs bottom-right on the scatter.

### 4 · Customer Insights
Active / New / % New / Revenue-per-customer cards, sales by segment & gender,
**New vs Returning** over time, sales by age band, and a customer-geography matrix.
- **Insight:** ~30–40% of buyers each year are net-new, but **Corporate customers
  spend the most per head** — a clear cross-sell/retention target.

### 5 · What-If Scenario Planner
Three live levers (Price Change %, Extra Discount %, Demand Uplift %) with
current-vs-projected cards and a category comparison chart.
- **Use it live in the demo:** raise Extra Discount and watch Projected Sales rise
  while **Projected Margin % falls** — then find the price/discount/demand mix that
  grows Sales Δ without eroding margin.

### 6 · Insights & Narrative
A written executive summary, recommendations, sales-by-year, and category mix —
a "so what" page to close the demo.

---

## Recommendations (the "outcomes")

1. **Own Q4.** The Nov–Dec surge (~1.5× baseline) repeats every year — pull
   inventory forward and staff up; it is the single biggest revenue lever.
2. **Protect margin on discount-led categories.** Use the What-If planner to cap
   extra discount where projected margin drops below the ~39% target.
3. **Invest behind the online channel** — it is structurally taking share.
4. **Grow revenue-per-customer** by converting new buyers toward Corporate-style
   repeat purchasing.

---

## Slicers & interactivity
Each page carries its own slicers (Year, Channel, Category, Segment, Region, Brand
as relevant). The conformed `Dim_Category` means the Category slicer filters Sales
**and** Targets together. The What-If page sliders recalculate every scenario
measure instantly.
