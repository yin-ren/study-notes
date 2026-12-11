#!/usr/bin/env bash
# Self-host the exact New Computer Modern font payload used by the pinned MathJax assets.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
archive="$(mktemp)"
trap 'rm -f -- "$archive"' EXIT
url=https://registry.npmjs.org/@mathjax/mathjax-newcm-font/-/mathjax-newcm-font-4.1.2.tgz
sha=b3cea0209e6b602592a1584129ba464d5888ee809a3964f07bd3fa00cedaee60
curl --fail --silent --show-error --location --max-time 45 --retry 2 "$url" -o "$archive"
printf '%s  %s\n' "$sha" "$archive" | sha256sum --check --status
python3 - "$archive" <<'PY'
from pathlib import Path, PurePosixPath
import sys
import tarfile

target = Path("assets/math-fonts/mathjax-newcm-font")
with tarfile.open(sys.argv[1], "r:gz") as packet:
    for member in packet:
        parts = PurePosixPath(member.name).parts
        if not member.isfile() or not parts or parts[0] != "package" or ".." in parts:
            continue
        if parts[1:3] in (("chtml", "woff2"), ("chtml", "dynamic")) or (
            len(parts) == 2 and parts[1].upper().startswith(("LICENSE", "OFL"))
        ):
            out = target.joinpath(*parts[1:])
            out.parent.mkdir(parents=True, exist_ok=True)
            with packet.extractfile(member) as stream:
                out.write_bytes(stream.read())
assert (target / "chtml/woff2/mjx-ncm-n.woff2").is_file()
assert (target / "chtml/dynamic/arrows.js").is_file()
PY
# The MathJax font npm distribution declares Apache-2.0 but does not ship a
# root license file; distribute the license text and its package provenance.
if test ! -f assets/math-fonts/mathjax-newcm-font/LICENSE; then
  cp assets/lib/mathjax/LICENSE assets/math-fonts/mathjax-newcm-font/LICENSE
fi
cat > assets/math-fonts/mathjax-newcm-font/SOURCE.txt <<'NOTICE'
MathJax-Newcm for MathJax v4
Upstream package: @mathjax/mathjax-newcm-font 4.1.2
Package source: https://www.npmjs.com/package/@mathjax/mathjax-newcm-font/v/4.1.2
The package declares Apache-2.0. The served font files and dynamic font data are unmodified.
NOTICE
