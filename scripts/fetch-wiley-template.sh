#!/usr/bin/env sh
set -eu

ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
TEMPLATE_DIR="$ROOT_DIR/paper/.wiley-template"
ZIP_PATH="$TEMPLATE_DIR/WileyDesign.zip"
URL="${WILEY_TEMPLATE_URL:-https://authors.wiley.com/asset/WileyDesign.zip}"

mkdir -p "$TEMPLATE_DIR"

if [ ! -f "$ZIP_PATH" ]; then
  tmp=$(mktemp "$TEMPLATE_DIR/.download.XXXXXX")
  trap 'rm -f "$tmp"' EXIT
  curl -L --fail --silent --show-error "$URL" -o "$tmp"
  unzip -tq "$tmp" >/dev/null
  mv "$tmp" "$ZIP_PATH"
fi

# The November 2026 archive moved its resources under a second directory.
# Resolve the class once and install just its build inputs at the common path.
python3 - "$ZIP_PATH" "$TEMPLATE_DIR/Optimal-Design-layout" <<'PY'
from pathlib import Path
import sys
from zipfile import ZipFile

dest = Path(sys.argv[2])
with ZipFile(sys.argv[1]) as z:
    classes = [p for p in z.namelist() if p.split("/")[-1] == "USG.cls" and not p.startswith("__MACOSX/")]
    if len(classes) != 1:
        raise SystemExit("Expected one USG.cls in the Wiley author template")
    root = classes[0][:-len("USG.cls")]
    files = {}
    for info in z.infolist():
        if not info.filename.startswith(root):
            continue
        path = info.filename[len(root):]
        if not (path in ("USG.cls", "images/Wiley_logo.eps", "images/Wiley_logo-eps-converted-to.pdf")
                or ("/" not in path and path.lower().endswith(".sty"))):
            continue
        if path in files or "\\" in path or not info.file_size:
            raise SystemExit("Invalid or duplicate Wiley resource")
        files[path] = z.read(info)
for name in ("USG.cls", "NJDnatbib.sty", "LETTERSP.STY", "images/Wiley_logo.eps",
             "images/Wiley_logo-eps-converted-to.pdf"):
    if name not in files:
        raise SystemExit("Missing Wiley resource: " + name)
# TeX checks that the supplied PDF rendition is at least as recent as its EPS.
for name in sorted(files, key=lambda path: path.endswith(".pdf")):
    content = files[name]
    p = dest/name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_bytes() != content:
        p.write_bytes(content)
logo = dest/"images/Wiley_logo-eps-converted-to.pdf"
if logo.stat().st_mtime_ns < (dest/"images/Wiley_logo.eps").stat().st_mtime_ns:
    logo.touch()
PY

printf 'Wiley LaTeX template is available at %s\n' "$TEMPLATE_DIR"
