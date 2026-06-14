"""
Post-processes PBIR visual.json files to add data roles the CLI bind doesn't
cover (scatter X/Y/Size, gauge Y/MaxValue, map Category/Size, matrix Columns)
and to fill textbox content (page titles + the insights narrative).
Run after build_visuals.sh.  python scripts/inject_roles.py
"""
import json, os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..",
                                     "RetailVista.Report", "definition", "pages"))


def vpath(page, visual):
    return os.path.join(ROOT, page, "visuals", visual, "visual.json")


def measure(table, name):
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": table}},
                                   "Property": name}},
            "queryRef": f"{table}.{name}", "nativeQueryRef": name}


def column(table, name):
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}},
                                 "Property": name}},
            "queryRef": f"{table}.{name}", "nativeQueryRef": name}


def set_roles(page, visual, roles):
    p = vpath(page, visual)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    qs = d["visual"].setdefault("query", {}).setdefault("queryState", {})
    for role, projs in roles.items():
        qs[role] = {"projections": projs}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    print(f"  roles -> {page}/{visual}: {', '.join(roles)}")


def set_textbox(page, visual, runs, align="left"):
    """runs: list of (text, style_dict)"""
    p = vpath(page, visual)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    paragraphs = []
    for line in runs:
        paragraphs.append({
            "horizontalTextAlignment": align,
            "textRuns": [{"value": line[0], "textStyle": line[1]}],
        })
    d["visual"].setdefault("objects", {})["general"] = [
        {"properties": {"paragraphs": paragraphs}}
    ]
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    print(f"  text  -> {page}/{visual} ({len(paragraphs)} paragraphs)")


TITLE = {"fontSize": "20pt", "fontWeight": "bold", "color": "#1F3A5F",
         "fontFamily": "Segoe UI Semibold"}
H2 = {"fontSize": "13pt", "fontWeight": "bold", "color": "#1F3A5F",
      "fontFamily": "Segoe UI Semibold"}
BODY = {"fontSize": "10.5pt", "color": "#33415C", "fontFamily": "Segoe UI"}
HINT = {"fontSize": "11pt", "color": "#5B6C8F", "fontFamily": "Segoe UI"}


def main():
    # ---- Advanced data roles ----
    set_roles("overview", "v_ov_map", {
        "Category": [column("Dim_Store", "City")],
        "Size": [measure("_Measures", "Total Sales")],
    })
    set_roles("trends", "v_tr_gauge", {
        "Y": [measure("_Measures", "Total Sales")],
        "MaxValue": [measure("_Measures", "Total Target")],
    })
    set_roles("product", "v_pr_sc", {
        "Details": [column("Dim_Product", "ProductName")],
        "X": [measure("_Measures", "Total Sales")],
        "Y": [measure("_Measures", "Gross Margin %")],
        "Size": [measure("_Measures", "Total Quantity")],
    })
    # add Year as column grouping on the trends matrix (keep existing Rows/Values)
    p = vpath("trends", "v_tr_mtx")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    d["visual"]["query"]["queryState"]["Columns"] = {
        "projections": [column("Dim_Date", "Year")]}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    print("  roles -> trends/v_tr_mtx: Columns")

    # ---- Page-title banners ----
    set_textbox("overview", "tb_title_overview",
                [("RetailVista  —  Executive Overview", TITLE)])
    set_textbox("trends", "tb_title_trends",
                [("Sales Trends & Targets", TITLE)], align="right")
    set_textbox("product", "tb_title_product",
                [("Product & Category Analysis", TITLE)], align="right")
    set_textbox("customer", "tb_title_customer",
                [("Customer Insights", TITLE)], align="right")
    set_textbox("insights", "tb_title_insights",
                [("Key Insights & Recommendations", TITLE)])

    # ---- Scenario hint ----
    set_textbox("scenario", "tb_title_scenario", [
        ("How to use this planner", H2),
        ("Move the three levers on the left to simulate a pricing / promotion / "
         "demand strategy. Every card and the chart above recalculate live via "
         "DAX What-If parameters — Projected Sales = Sales × (1 + Price "
         "Change) × (1 + Demand Uplift) × (1 − Extra Discount).", BODY),
        ("Watch the trade-off: deeper discounts lift volume but compress margin. "
         "Find the combination that grows Sales Δ without eroding Projected "
         "Margin %.", BODY),
    ])

    # ---- Insights narrative ----
    set_textbox("insights", "tb_in_narrative", [
        ("Business Story (FY2023–FY2025)", H2),
        ("•  Revenue grew from ~$17M to ~$26M, a ~14% compound annual growth "
         "rate, with a pronounced Q4 holiday peak each year (Nov–Dec ~1.5× "
         "the spring baseline).", BODY),
        ("•  Electronics and Apparel together drive over half of revenue; "
         "Beauty & Health is small but carries the highest gross margin %.", BODY),
        ("•  Online overtakes in-store mix as the channel share climbs each "
         "year — a structural shift worth investing behind.", BODY),
        ("•  ~30–40% of buyers each year are net-new customers, but "
         "revenue-per-customer is highest in the Corporate segment.", BODY),
        ("•  Target attainment is uneven: some Region × Category cells "
         "consistently beat plan while others lag — see the Sales Trends page.", BODY),
        ("Recommendations", H2),
        ("1.  Double-down on Q4: pull promotional inventory forward and staff for "
         "the Nov–Dec surge.", BODY),
        ("2.  Protect margin on discount-led categories — use the What-If "
         "planner to cap extra discount where margin falls below target.", BODY),
        ("3.  Accelerate the online channel and convert new buyers into repeat "
         "Corporate-style accounts to lift revenue-per-customer.", BODY),
    ])


if __name__ == "__main__":
    main()
    print("Done.")
