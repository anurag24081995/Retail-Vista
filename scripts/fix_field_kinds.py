"""
Corrects Measure/Column miscategorisation in report visuals against model truth.

The pbi-cli `visual bind --field/--value` flags classify references as *Measure*.
For slicers and for table columns that are really dimension columns, that produces
a `Measure` reference to a column, which Power BI Desktop rejects with
"Failed to load the report". This pass reclassifies every projection's
Measure<->Column kind to match what the object actually is in the semantic model.

Run after build_visuals.sh / inject_roles.py:
    python scripts/fix_field_kinds.py
"""
import json, glob, os, sys, clr

DLLS = r"C:\Users\AnuragGupta\pipx\venvs\pbi-cli-tool\Lib\site-packages\pbi_cli\dlls"
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(DLLS)
clr.AddReference(os.path.join(DLLS, "Microsoft.AnalysisServices.Tabular.dll"))
from Microsoft.AnalysisServices.Tabular import TmdlSerializer  # noqa: E402

m = TmdlSerializer.DeserializeDatabaseFromFolder(
    os.path.join(ROOT, "RetailVista.SemanticModel", "definition")).Model
cols, meas = set(), set()
for t in m.Tables:
    for c in t.Columns:
        cols.add((t.Name, c.Name))
    for me in t.Measures:
        meas.add((t.Name, me.Name))


def fix(node):
    n = 0
    if isinstance(node, dict):
        for kind in ("Measure", "Column"):
            if kind in node and isinstance(node[kind], dict):
                inner = node[kind]
                ent = inner.get("Expression", {}).get("SourceRef", {}).get("Entity")
                prop = inner.get("Property")
                is_col = (ent, prop) in cols
                is_meas = (ent, prop) in meas
                if kind == "Measure" and is_col and not is_meas:
                    node["Column"] = node.pop("Measure")
                    n += 1
                elif kind == "Column" and is_meas and not is_col:
                    node["Measure"] = node.pop("Column")
                    n += 1
        for v in list(node.values()):
            n += fix(v)
    elif isinstance(node, list):
        for v in node:
            n += fix(v)
    return n


total = files = 0
for vp in glob.glob(os.path.join(ROOT, "RetailVista.Report", "definition",
                                 "pages", "*", "visuals", "*", "visual.json")):
    d = json.load(open(vp, encoding="utf-8"))
    c = fix(d)
    if c:
        json.dump(d, open(vp, "w", encoding="utf-8"), indent=2)
        files += 1
        total += c
        print(f"  fixed {c} ref(s) in {os.path.basename(os.path.dirname(vp))}")
print(f"Corrected {total} references across {files} visuals.")
