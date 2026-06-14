#!/usr/bin/env bash
# Balanced full-canvas re-grid (1280x720). Bands: slicer y24 h64 | KPI y104 h96
# | row1 y216 h232 | row2 y464 h232. Margin 24, gutter 16, usable width 1232.
set -uo pipefail
cd "$(dirname "$0")/.."
u(){ pbi visual --no-sync update "$1" --page "$2" --x "$3" --y "$4" --width "$5" --height "$6" >/dev/null 2>&1 || echo "FAIL update $1/$2"; }
a(){ pbi visual --no-sync add --page "$1" --type "$2" --name "$3" --x "$4" --y "$5" --width "$6" --height "$7" >/dev/null 2>&1 || echo "FAIL add $3"; }
b(){ local n="$1" p="$2"; shift 2; pbi visual --no-sync bind "$n" --page "$p" "$@" >/dev/null 2>&1 || echo "FAIL bind $n"; }
t(){ pbi visual --no-sync set-container "$1" --page "$2" --title "$3" >/dev/null 2>&1 || true; }

# ---------- Overview ----------
P=overview
u slc_ov_year $P  24 24 400 64
u slc_ov_chan $P 440 24 400 64
u slc_ov_cat  $P 856 24 400 64
u c_ov_sales  $P  24 104 233 96
u c_ov_margin $P 273 104 233 96
u c_ov_orders $P 522 104 233 96
u c_ov_aov    $P 771 104 233 96
u c_ov_yoy    $P 1020 104 236 96
u v_ov_trend  $P  24 216 600 232
u v_ov_cat    $P 640 216 300 232
u v_ov_map    $P 956 216 300 232
u v_ov_chan   $P  24 464 300 232
u v_ov_region $P 340 464 580 232
u v_ov_topprod $P 936 464 320 232

# ---------- Trends ----------
P=trends
u slc_tr_year $P  24 24 400 64
u slc_tr_time $P 440 24 400 64
u slc_tr_cat  $P 856 24 400 64
u k_tr_target $P  24 104 300 96
u c_tr_var    $P 340 104 217 96
u c_tr_attain $P 573 104 217 96
u c_tr_mat    $P 806 104 217 96
u c_tr_roll   $P 1039 104 217 96
u v_tr_combo  $P  24 216 760 232
u v_tr_gauge  $P 800 216 456 232
u v_tr_wf     $P  24 464 608 232
u v_tr_mtx    $P 648 464 608 232

# ---------- Product ----------
P=product
u slc_pr_year  $P  24 24 400 64
u slc_pr_cat   $P 440 24 400 64
u slc_pr_brand $P 856 24 400 64
u c_pr_sales   $P  24 104 400 96
u c_pr_margin  $P 440 104 400 96
u c_pr_qty     $P 856 104 400 96
u v_pr_topn    $P  24 216 400 232
u v_pr_sc      $P 440 216 408 232
u v_pr_tree    $P 864 216 392 232
u v_pr_tbl     $P  24 464 1232 232

# ---------- Customer ----------
P=customer
u slc_cu_year $P  24 24 400 64
u slc_cu_seg  $P 440 24 400 64
u slc_cu_reg  $P 856 24 400 64
u c_cu_active $P  24 104 296 96
u c_cu_new    $P 336 104 296 96
u c_cu_pctnew $P 648 104 296 96
u c_cu_rev    $P 960 104 296 96
u v_cu_seg    $P  24 216 300 232
u v_cu_newret $P 340 216 600 232
u v_cu_age    $P 956 216 300 232
u v_cu_geo    $P  24 464 760 232
u v_cu_gender $P 800 464 456 232

# ---------- Scenario (left rail of sliders, right cards + big chart) ----------
P=scenario
u p_demand $P  24 24 296 213
u p_disc   $P  24 253 296 213
u p_price  $P  24 482 296 213
u s_base     $P 340 24 294 130
u s_proj     $P 650 24 294 130
u s_uplift   $P 962 24 294 130
u s_bmargin  $P 340 170 294 130
u s_pmargin  $P 650 170 294 130
u s_upct     $P 962 170 294 130
u s_compare  $P 340 316 916 380

# ---------- Insights (4 cards + 2x2 chart grid; add line + matrix) ----------
P=insights
u c_in_sales  $P  24 24 296 96
u c_in_margin $P 336 24 296 96
u c_in_yoy    $P 648 24 296 96
u c_in_cust   $P 960 24 296 96
a $P line   v_in_trend  24 136 608 270
b v_in_trend  $P --category "Dim_Date[MonthYear]" --value "_Measures[Total Sales]" --value "_Measures[Sales PY]"
t v_in_trend  $P "Revenue Trend vs Prior Year"
u v_in_year   $P 648 136 608 270
a $P matrix v_in_matrix 648 422 608 274
b v_in_matrix $P --row "Dim_Category[Category]" --value "_Measures[Total Sales]" --value "_Measures[Gross Margin %]" --value "_Measures[Sales YoY %]"
t v_in_matrix $P "Category Performance"
u v_in_cat    $P  24 422 608 274

echo "layout2 done"
