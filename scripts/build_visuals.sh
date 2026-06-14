#!/usr/bin/env bash
# Builds every visual on every page of RetailVista. Idempotent enough to re-run
# after a `pbi visual bulk-delete`. All commands use --no-sync (Desktop closed).
set -uo pipefail
cd "$(dirname "$0")/.."

ERRLOG=/tmp/rv_build_errs.txt
: > "$ERRLOG"

run() {
  # run a pbi command, capture errors
  out=$(pbi visual --no-sync "$@" 2>&1)
  if echo "$out" | grep -qiE "error|traceback|usage:"; then
    echo "FAIL: visual $* :: $(echo "$out" | grep -iE 'error|usage' | head -1)" | tee -a "$ERRLOG"
  fi
}
add()  { run add --page "$1" --type "$2" --name "$3" --x "$4" --y "$5" --width "$6" --height "$7"; }
bind() { local n="$1" p="$2"; shift 2; run bind "$n" --page "$p" "$@"; }
title(){ run set-container "$1" --page "$2" --title "$3"; }

# =====================================================================
# PAGE 1 — Executive Overview
# =====================================================================
P=overview
add $P slicer slc_ov_year   600 12 200 48; bind slc_ov_year  $P --field "Dim_Date[Year]"
add $P slicer slc_ov_chan   808 12 180 48; bind slc_ov_chan  $P --field "Fact_Sales[Channel]"
add $P slicer slc_ov_cat    996 12 268 48; bind slc_ov_cat   $P --field "Dim_Category[Category]"

add $P card c_ov_sales      16  72 240 104; bind c_ov_sales  $P --field "_Measures[Total Sales]";      title c_ov_sales  $P "Total Sales"
add $P card c_ov_margin     264 72 240 104; bind c_ov_margin $P --field "_Measures[Gross Margin %]";   title c_ov_margin $P "Gross Margin %"
add $P card c_ov_orders     512 72 240 104; bind c_ov_orders $P --field "_Measures[Order Count]";      title c_ov_orders $P "Orders"
add $P card c_ov_aov        760 72 240 104; bind c_ov_aov    $P --field "_Measures[Avg Order Value]";  title c_ov_aov    $P "Avg Order Value"
add $P card c_ov_yoy       1008 72 256 104; bind c_ov_yoy    $P --field "_Measures[Sales YoY %]";      title c_ov_yoy    $P "YoY Growth"

add $P line  v_ov_trend     16 188 610 266; bind v_ov_trend $P --category "Dim_Date[MonthYear]" --value "_Measures[Total Sales]" --value "_Measures[Sales PY]"; title v_ov_trend $P "Revenue Trend vs Prior Year"
add $P clustered_bar v_ov_cat 638 188 300 266; bind v_ov_cat $P --category "Dim_Category[Category]" --value "_Measures[Total Sales]"; title v_ov_cat $P "Sales by Category"
add $P map   v_ov_map      950 188 314 266; title v_ov_map $P "Sales by Region"   # roles injected by inject_roles.py

add $P donut v_ov_chan     16 466 300 238; bind v_ov_chan $P --category "Fact_Sales[Channel]" --value "_Measures[Total Sales]"; title v_ov_chan $P "Sales by Channel"
add $P matrix v_ov_region 328 466 560 238; bind v_ov_region $P --row "Dim_Store[Region]" --value "_Measures[Total Sales]" --value "_Measures[Gross Profit]" --value "_Measures[Sales YoY %]"; title v_ov_region $P "Region Performance"
add $P bar   v_ov_topprod 900 466 364 238; bind v_ov_topprod $P --category "Dim_Product[ProductName]" --value "_Measures[Total Sales]"; title v_ov_topprod $P "Top Products"

# =====================================================================
# PAGE 2 — Sales Trends & Targets
# =====================================================================
P=trends
add $P slicer slc_tr_year  16 12 200 48; bind slc_tr_year $P --field "Dim_Date[Year]"
add $P slicer slc_tr_time 224 12 220 48; bind slc_tr_time $P --field "Time Intelligence[Time Calc]"
add $P slicer slc_tr_cat  452 12 240 48; bind slc_tr_cat  $P --field "Dim_Category[Category]"

add $P kpi  k_tr_target    16  72 300 130; bind k_tr_target $P --indicator "_Measures[Total Sales]" --goal "_Measures[Total Target]"; title k_tr_target $P "Sales vs Target"
add $P card c_tr_var      324  72 240 130; bind c_tr_var    $P --field "_Measures[Target Variance]";  title c_tr_var $P "Target Variance"
add $P card c_tr_attain   572  72 240 130; bind c_tr_attain $P --field "_Measures[Sales vs Target %]"; title c_tr_attain $P "Target Attainment"
add $P card c_tr_mat      820  72 240 130; bind c_tr_mat    $P --field "_Measures[Sales MAT]";        title c_tr_mat $P "Moving Annual Total"
add $P card c_tr_roll    1068  72 196 130; bind c_tr_roll   $P --field "_Measures[Sales Rolling 3M Avg]"; title c_tr_roll $P "Rolling 3M Avg"

add $P line  v_tr_combo   16 214 760 240; bind v_tr_combo $P --category "Dim_Date[MonthYear]" --value "_Measures[Total Sales]" --value "_Measures[Sales Rolling 3M Avg]"; title v_tr_combo $P "Sales with 3-Month Moving Average"
add $P gauge v_tr_gauge  788 214 476 240; title v_tr_gauge $P "Sales vs Target"   # Y + MaxValue injected

add $P waterfall v_tr_wf  16 466 620 238; bind v_tr_wf $P --category "Dim_Date[MonthYear]" --value "_Measures[Sales YoY]"; title v_tr_wf $P "YoY Movement by Month"
add $P matrix v_tr_mtx   652 466 612 238; bind v_tr_mtx $P --row "Dim_Category[Category]" --value "_Measures[Total Sales]" --value "_Measures[Gross Profit]" --value "_Measures[Sales YoY %]"; title v_tr_mtx $P "Category Performance"   # Year columns injected

# =====================================================================
# PAGE 3 — Product & Category
# =====================================================================
P=product
add $P slicer slc_pr_year  16 12 200 48; bind slc_pr_year $P --field "Dim_Date[Year]"
add $P slicer slc_pr_cat  224 12 240 48; bind slc_pr_cat  $P --field "Dim_Category[Category]"
add $P slicer slc_pr_brand 472 12 240 48; bind slc_pr_brand $P --field "Dim_Product[Brand]"

add $P card c_pr_sales    760 12 168 48; bind c_pr_sales  $P --field "_Measures[Total Sales]"
add $P card c_pr_margin   936 12 160 48; bind c_pr_margin $P --field "_Measures[Gross Margin %]"
add $P card c_pr_qty     1104 12 160 48; bind c_pr_qty    $P --field "_Measures[Total Quantity]"

add $P bar v_pr_topn      16 72 420 250; bind v_pr_topn $P --category "Dim_Product[ProductName]" --value "_Measures[Total Sales]"; title v_pr_topn $P "Top 10 Products by Revenue"
add $P scatter v_pr_sc   448 72 380 250; title v_pr_sc $P "Margin vs Revenue (bubble = units)"   # X/Y/Size/Details injected
add $P treemap v_pr_tree 840 72 424 250; bind v_pr_tree $P --category "Dim_Product[Subcategory]" --value "_Measures[Total Sales]"; title v_pr_tree $P "Revenue by Subcategory"

add $P table v_pr_tbl 16 334 1248 370; bind v_pr_tbl $P --value "Dim_Product[ProductName]" --value "Dim_Product[Category]" --value "_Measures[Total Sales]" --value "_Measures[Gross Margin %]" --value "_Measures[Total Quantity]" --value "_Measures[Product Rank]" --value "_Measures[Product ABC Segment]"; title v_pr_tbl $P "Product Detail with ABC Classification"

# =====================================================================
# PAGE 4 — Customer Insights
# =====================================================================
P=customer
add $P slicer slc_cu_year  16 12 200 48; bind slc_cu_year $P --field "Dim_Date[Year]"
add $P slicer slc_cu_seg  224 12 220 48; bind slc_cu_seg  $P --field "Dim_Customer[Segment]"
add $P slicer slc_cu_reg  452 12 220 48; bind slc_cu_reg  $P --field "Dim_Customer[Region]"

add $P card c_cu_active   16  72 240 104; bind c_cu_active $P --field "_Measures[Active Customers]";     title c_cu_active $P "Active Customers"
add $P card c_cu_new     264  72 240 104; bind c_cu_new    $P --field "_Measures[New Customers]";        title c_cu_new $P "New Customers"
add $P card c_cu_pctnew  512  72 240 104; bind c_cu_pctnew $P --field "_Measures[% New Customers]";      title c_cu_pctnew $P "% New Customers"
add $P card c_cu_rev     760  72 504 104; bind c_cu_rev    $P --field "_Measures[Revenue per Customer]"; title c_cu_rev $P "Revenue per Customer"

add $P donut v_cu_seg     16 188 300 240; bind v_cu_seg $P --category "Dim_Customer[Segment]" --value "_Measures[Total Sales]"; title v_cu_seg $P "Sales by Segment"
add $P clustered_column v_cu_newret 328 188 620 240; bind v_cu_newret $P --category "Dim_Date[MonthYear]" --value "_Measures[New Customers]" --value "_Measures[Returning Customers]"; title v_cu_newret $P "New vs Returning Customers"
add $P bar v_cu_age      964 188 300 240; bind v_cu_age $P --category "Dim_Customer[AgeBand]" --value "_Measures[Total Sales]"; title v_cu_age $P "Sales by Age Band"

add $P matrix v_cu_geo    16 440 760 264; bind v_cu_geo $P --row "Dim_Customer[Country]" --value "_Measures[Total Sales]" --value "_Measures[Active Customers]" --value "_Measures[Avg Order Value]"; title v_cu_geo $P "Customer Geography"
add $P donut v_cu_gender 792 440 472 264; bind v_cu_gender $P --category "Dim_Customer[Gender]" --value "_Measures[Total Sales]"; title v_cu_gender $P "Sales by Gender"

# =====================================================================
# PAGE 5 — What-If Scenario Planner
# =====================================================================
P=scenario
add $P slicer p_price   16  72 300 120; bind p_price  $P --field "Price Change %[Price Change %]";   title p_price  $P "Price Change %"
add $P slicer p_disc    16 200 300 120; bind p_disc   $P --field "Extra Discount %[Extra Discount %]"; title p_disc $P "Extra Discount %"
add $P slicer p_demand  16 328 300 120; bind p_demand $P --field "Demand Uplift %[Demand Uplift %]"; title p_demand $P "Demand Uplift %"

add $P card s_base      340  72 280 120; bind s_base      $P --field "_Measures[Total Sales]";         title s_base $P "Current Sales"
add $P card s_proj      636  72 280 120; bind s_proj      $P --field "_Measures[Projected Sales]";      title s_proj $P "Projected Sales"
add $P card s_uplift    932  72 332 120; bind s_uplift    $P --field "_Measures[Sales Uplift Delta]";   title s_uplift $P "Sales Delta"
add $P card s_bmargin   340 200 280 120; bind s_bmargin   $P --field "_Measures[Gross Margin %]";       title s_bmargin $P "Current Margin %"
add $P card s_pmargin   636 200 280 120; bind s_pmargin   $P --field "_Measures[Projected Margin %]";    title s_pmargin $P "Projected Margin %"
add $P card s_upct      932 200 332 120; bind s_upct      $P --field "_Measures[Sales Uplift %]";        title s_upct $P "Sales Uplift %"

add $P clustered_column s_compare 340 336 924 368; bind s_compare $P --category "Dim_Category[Category]" --value "_Measures[Total Sales]" --value "_Measures[Projected Sales]"; title s_compare $P "Current vs Projected Sales by Category"

# =====================================================================
# PAGE 6 — Insights & Narrative
# =====================================================================
P=insights
add $P card c_in_sales   16  72 300 104; bind c_in_sales  $P --field "_Measures[Total Sales]";     title c_in_sales $P "Total Sales (3 yrs)"
add $P card c_in_margin 324  72 240 104; bind c_in_margin $P --field "_Measures[Gross Margin %]";  title c_in_margin $P "Gross Margin %"
add $P card c_in_yoy    572  72 240 104; bind c_in_yoy    $P --field "_Measures[Sales YoY %]";     title c_in_yoy $P "YoY Growth"
add $P card c_in_cust   820  72 444 104; bind c_in_cust   $P --field "_Measures[Active Customers]"; title c_in_cust $P "Active Customers"

add $P textbox tb_in_narrative 16 188 820 516
add $P clustered_column v_in_year 852 188 412 250; bind v_in_year $P --category "Dim_Date[Year]" --value "_Measures[Total Sales]"; title v_in_year $P "Sales by Year"
add $P treemap v_in_cat 852 450 412 254; bind v_in_cat $P --category "Dim_Category[Category]" --value "_Measures[Total Sales]"; title v_in_cat $P "Category Mix"

# Page-title banner textboxes (text injected later by inject_text.py)
add overview textbox tb_title_overview 16 12 560 48
add trends   textbox tb_title_trends   716 12 548 48
add product  textbox tb_title_product  716 12 548 48
add customer textbox tb_title_customer 716 12 548 48
add scenario textbox tb_title_scenario 340 470 924 234
add insights textbox tb_title_insights 16 12 1248 44

echo "=== BUILD COMPLETE ==="
if [ -s "$ERRLOG" ]; then echo "ERRORS:"; cat "$ERRLOG"; else echo "No errors."; fi
