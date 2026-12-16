"""Generate the demo in docs/ for GitHub Pages on MichTru/maxtatoo."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(root / "build.py")], check=True)
docs = root / "docs"
if docs.exists():
    shutil.rmtree(docs)
shutil.copytree(root / "dist", docs, ignore=shutil.ignore_patterns("_headers"))
(docs / ".nojekyll").touch()
for page in docs.rglob("*.html"):
    source = page.read_text(encoding="utf-8")
    source = re.sub(r'srcset="([^"]*)"', lambda match: 'srcset="' + match[1].replace(", /", ", /maxtatoo/") + '"', source)
    page.write_text(re.sub(r'(\b(?:href|src|srcset)="/)(?!/)', r'\1maxtatoo/', source), encoding="utf-8")
css = docs / "site.css"
css.write_text(css.read_text(encoding="utf-8").replace('url("/media/', 'url("/maxtatoo/media/'), encoding="utf-8")
