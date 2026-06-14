"""
Offline sanity checks for the TMDL model (can't replace opening in Desktop,
but catches column-name typos and broken relationship endpoints).
"""
import csv, os, re, glob

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
TBLDIR = os.path.join(ROOT, "RetailVista.SemanticModel", "definition", "tables")

# import-table -> csv file
IMPORT = {
    "Dim_Date": "Dim_Date.csv", "Dim_Product": "Dim_Product.csv",
    "Dim_Store": "Dim_Store.csv", "Dim_Customer": "Dim_Customer.csv",
    "Dim_Promotion": "Dim_Promotion.csv", "Fact_Sales": "Fact_Sales.csv",
    "Fact_Targets": "Fact_Targets.csv",
}

problems = []


def csv_headers(fn):
    with open(os.path.join(DATA, fn), encoding="utf-8") as f:
        return next(csv.reader(f))


def parse_table(path):
    """return (table_name, {column_name: sourceColumn}, transform_cols)"""
    name = None
    cols = {}
    cur = None
    transform = []
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    m = re.search(r"^table\s+('?)([^'\n]+)\1", txt, re.M)
    if m:
        name = m.group(2).strip()
    for line in txt.splitlines():
        cm = re.match(r"\tcolumn\s+('?)([^'\n]+?)\1\s*$", line)
        if cm:
            cur = cm.group(2).strip()
            cols[cur] = None
            continue
        sm = re.match(r"\t\tsourceColumn:\s*(.+)$", line)
        if sm and cur:
            cols[cur] = sm.group(1).strip()
    # transform column names from the M (Table.TransformColumnTypes {{"col", ...}})
    for tm in re.finditer(r'\{\{"([^"]+)",', txt):
        transform.append(tm.group(1))
    # also catch subsequent {"col",
    for tm in re.finditer(r',\s*\{"([^"]+)",', txt):
        transform.append(tm.group(1))
    return name, cols, transform


tables = {}
for path in glob.glob(os.path.join(TBLDIR, "*.tmdl")):
    nm, cols, transform = parse_table(path)
    tables[nm] = {"cols": cols, "transform": transform, "path": os.path.basename(path)}

print("== Tables parsed ==")
for nm, info in sorted(tables.items()):
    print(f"  {nm:20s} cols={len(info['cols'])}")

print("\n== Import table column checks (CSV header vs TMDL sourceColumn) ==")
for tname, fn in IMPORT.items():
    headers = set(csv_headers(fn))
    info = tables.get(tname)
    if not info:
        problems.append(f"[MISSING TABLE] {tname}")
        continue
    src = {v for v in info["cols"].values() if v and not v.startswith("[")}
    missing = src - headers
    if missing:
        problems.append(f"[{tname}] sourceColumns not in CSV: {sorted(missing)}  (CSV has {sorted(headers)})")
    # transform names must also be CSV headers
    badtx = set(info["transform"]) - headers
    if badtx:
        problems.append(f"[{tname}] M transform cols not in CSV: {sorted(badtx)}")
    print(f"  {tname:16s} OK ({len(src)} mapped, csv={len(headers)})")

print("\n== Relationship endpoint checks ==")
relpath = os.path.join(ROOT, "RetailVista.SemanticModel", "definition", "relationships.tmdl")
rel = open(relpath, encoding="utf-8").read()
for m in re.finditer(r"(from|to)Column:\s*([^\.]+)\.(.+)", rel):
    side, tbl, col = m.group(1), m.group(2).strip(), m.group(3).strip()
    info = tables.get(tbl)
    if not info:
        problems.append(f"[REL] table '{tbl}' not found ({side})")
    elif col not in info["cols"]:
        problems.append(f"[REL] {tbl}[{col}] column not defined ({side})")
    else:
        print(f"  {side:4s} {tbl}.{col}  OK")

print("\n== RESULT ==")
if problems:
    print("PROBLEMS FOUND:")
    for p in problems:
        print("  !!", p)
else:
    print("No structural problems found.")
