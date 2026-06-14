"""
Cross-check every field reference in every report visual against the actual
objects in the semantic model. A reference to a non-existent table/column/measure
is a common cause of Power BI's 'Failed to load the report'.
"""
import os, sys, json, glob, clr

DLLS = r"C:\Users\AnuragGupta\pipx\venvs\pbi-cli-tool\Lib\site-packages\pbi_cli\dlls"
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
MODEL = os.path.join(ROOT, "RetailVista.SemanticModel", "definition")
PAGES = os.path.join(ROOT, "RetailVista.Report", "definition", "pages")

sys.path.append(DLLS)
clr.AddReference(os.path.join(DLLS, "Microsoft.AnalysisServices.Tabular.dll"))
from Microsoft.AnalysisServices.Tabular import TmdlSerializer  # noqa: E402

db = TmdlSerializer.DeserializeDatabaseFromFolder(MODEL)
model = db.Model

# Build set of valid Entity.Property references
columns = set()
measures = set()
tables = set()
for t in model.Tables:
    tables.add(t.Name)
    for c in t.Columns:
        columns.add((t.Name, c.Name))
    for m in t.Measures:
        measures.add((t.Name, m.Name))

print(f"Model: {len(tables)} tables, {len(columns)} columns, {len(measures)} measures\n")

problems = []


def walk(obj, ent_prop):
    """recursively find {'Column'|'Measure': {'Expression':{'SourceRef':{'Entity':..}},'Property':..}}"""
    if isinstance(obj, dict):
        for kind in ("Column", "Measure"):
            if kind in obj and isinstance(obj[kind], dict):
                node = obj[kind]
                ent = node.get("Expression", {}).get("SourceRef", {}).get("Entity")
                prop = node.get("Property")
                if ent and prop:
                    ent_prop.append((kind, ent, prop))
        for v in obj.values():
            walk(v, ent_prop)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, ent_prop)


for vpath in glob.glob(os.path.join(PAGES, "*", "visuals", "*", "visual.json")):
    d = json.load(open(vpath, encoding="utf-8"))
    refs = []
    walk(d, refs)
    page = vpath.split(os.sep)[-4]
    vis = vpath.split(os.sep)[-2]
    for kind, ent, prop in refs:
        if ent not in tables:
            problems.append(f"{page}/{vis}: table '{ent}' does not exist (ref {ent}[{prop}])")
        elif kind == "Column":
            if (ent, prop) not in columns:
                if (ent, prop) in measures:
                    problems.append(f"{page}/{vis}: '{ent}'[{prop}] referenced as COLUMN but it is a MEASURE")
                else:
                    problems.append(f"{page}/{vis}: column '{ent}'[{prop}] not found")
        elif kind == "Measure":
            if (ent, prop) not in measures:
                if (ent, prop) in columns:
                    problems.append(f"{page}/{vis}: '{ent}'[{prop}] referenced as MEASURE but it is a COLUMN")
                else:
                    problems.append(f"{page}/{vis}: measure '{ent}'[{prop}] not found")

print("== RESULT ==")
if problems:
    print("BROKEN REFERENCES:")
    for p in problems:
        print("  !!", p)
    sys.exit(1)
else:
    print("All visual field references resolve to real model objects.")
