#!/usr/bin/env bash
# Re-grid all pages on a 24px margin / 16px gutter system, canvas 1280x720.
set -uo pipefail
cd "$(dirname "$0")/.."
u() { pbi visual --no-sync update "$1" --page "$2" --x "$3" --y "$4" --width "$5" --height "$6" >/dev/null 2>&1 || echo "FAIL $1/$2"; }

# ---------------- Overview ----------------
P=overview
u slc_ov_year   $P  24 24 200 48
u slc_ov_chan   $P 240 24 200 48
u slc_ov_cat    $P 456 24 240 48
u c_ov_sales    $P  24 88 233 96
u c_ov_margin   $P 273 88 233 96
u c_ov_orders   $P 522 88 233 96
u c_ov_aov      $P 771 88 233 96
u c_ov_yoy      $P 1020 88 236 96
u v_ov_trend    $P  24 200 600 250
u v_ov_cat      $P 640 200 300 250
u v_ov_map      $P 956 200 300 250
u v_ov_chan     $P  24 466 300 230
u v_ov_region   $P 340 466 580 230
u v_ov_topprod  $P 936 466 320 230

# ---------------- Trends ----------------
P=trends
u slc_tr_year   $P  24 24 200 48
u slc_tr_time   $P 240 24 220 48
u slc_tr_cat    $P 476 24 240 48
u k_tr_target   $P  24 88 300 110
u c_tr_var      $P 340 88 217 110
u c_tr_attain   $P 573 88 217 110
u c_tr_mat      $P 806 88 217 110
u c_tr_roll     $P 1039 88 217 110
u v_tr_combo    $P  24 214 760 222
u v_tr_gauge    $P 800 214 456 222
u v_tr_wf       $P  24 452 608 244
u v_tr_mtx      $P 648 452 608 244

# ---------------- Product ----------------
P=product
u slc_pr_year   $P  24 24 200 48
u slc_pr_cat    $P 240 24 240 48
u slc_pr_brand  $P 496 24 240 48
u c_pr_sales    $P 760 24 160 48
u c_pr_margin   $P 936 24 160 48
u c_pr_qty      $P 1096 24 160 48
u v_pr_topn     $P  24 88 400 250
u v_pr_sc       $P 440 88 380 250
u v_pr_tree     $P 836 88 420 250
u v_pr_tbl      $P  24 354 1232 342

# ---------------- Customer ----------------
P=customer
u slc_cu_year   $P  24 24 200 48
u slc_cu_seg    $P 240 24 220 48
u slc_cu_reg    $P 476 24 220 48
u c_cu_active   $P  24 88 296 96
u c_cu_new      $P 336 88 296 96
u c_cu_pctnew   $P 648 88 296 96
u c_cu_rev      $P 960 88 296 96
u v_cu_seg      $P  24 200 300 240
u v_cu_newret   $P 340 200 600 240
u v_cu_age      $P 956 200 300 240
u v_cu_geo      $P  24 456 760 240
u v_cu_gender   $P 800 456 456 240

# ---------------- Scenario ----------------
P=scenario
u p_price       $P  24 88 300 120
u p_disc        $P  24 224 300 120
u p_demand      $P  24 360 300 120
u s_base        $P 340 88 294 120
u s_proj        $P 650 88 294 120
u s_uplift      $P 962 88 294 120
u s_bmargin     $P 340 224 294 120
u s_pmargin     $P 650 224 294 120
u s_upct        $P 962 224 294 120
u s_compare     $P 340 360 916 336

# ---------------- Insights ----------------
P=insights
u c_in_sales    $P  24 24 296 96
u c_in_margin   $P 336 24 296 96
u c_in_yoy      $P 648 24 296 96
u c_in_cust     $P 960 24 296 96
u v_in_year     $P  24 136 608 560
u v_in_cat      $P 648 136 608 560

echo "layout done"
