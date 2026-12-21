import json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
    docs = Path(td) / "docs"
    docs.mkdir()
    (docs / "intro.md").write_text("# Getting Started\nInstall in 10 seconds.\n", encoding="utf-8")
    out = Path(td) / "llms.txt"
    r1 = subprocess.run([sys.executable, str(ROOT / "llms_txt_gen.py"), "generate", str(docs), "--site-name", "Demo", "--base-url", "https://example.com", "--output", str(out)], capture_output=True, text=True)
    assert r1.returncode == 0, r1.stdout + r1.stderr
    r2 = subprocess.run([sys.executable, str(ROOT / "llms_txt_gen.py"), "validate", str(out)], capture_output=True, text=True)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert json.loads(r2.stdout)["valid"] is True
print("llms-txt-gen smoke ok (2 tests)")
