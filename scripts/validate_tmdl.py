"""
Offline TMDL validator using the SAME parser Power BI Desktop uses
(Microsoft.AnalysisServices.Tabular, bundled with pbi-cli). Parses the model
folder and reports the exact line/file of any TMDL error.

    python scripts/validate_tmdl.py
"""
import os, sys, glob, clr  # clr from pythonnet

DLLS = r"C:\Users\AnuragGupta\pipx\venvs\pbi-cli-tool\Lib\site-packages\pbi_cli\dlls"
MODEL = os.path.normpath(os.path.join(os.path.dirname(__file__), "..",
                                     "RetailVista.SemanticModel", "definition"))

sys.path.append(DLLS)
clr.AddReference(os.path.join(DLLS, "Microsoft.AnalysisServices.Tabular.dll"))
from Microsoft.AnalysisServices.Tabular import TmdlSerializer  # noqa: E402

print(f"Parsing model folder: {MODEL}")
try:
    db = TmdlSerializer.DeserializeDatabaseFromFolder(MODEL)
    model = db.Model
    print("\nTMDL PARSED SUCCESSFULLY [OK]")
    print(f"  Database         : {db.Name}")
    print(f"  Compatibility    : {db.CompatibilityLevel}")
    print(f"  Tables           : {model.Tables.Count}")
    total_m = sum(t.Measures.Count for t in model.Tables)
    print(f"  Measures         : {total_m}")
    print(f"  Relationships    : {model.Relationships.Count}")
    print(f"  Expressions      : {model.Expressions.Count}")
    print("\n  Table inventory:")
    for t in model.Tables:
        kind = ""
        if t.CalculationGroup is not None:
            kind = " [calc group]"
        print(f"    - {t.Name}: {t.Columns.Count} cols, {t.Measures.Count} measures{kind}")
except Exception as e:  # noqa: BLE001
    print("\nTMDL PARSE FAILED [X]")
    print(f"  {type(e).__name__}: {e}")
    sys.exit(1)
