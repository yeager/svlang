#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(dpkg-parsechangelog -SVersion)
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
pkg="$root/svlang"
install -d "$pkg/DEBIAN" "$pkg/usr/lib/python3/dist-packages" "$pkg/usr/bin" "$pkg/usr/share/man/man1"
cp -R src/svlang "$pkg/usr/lib/python3/dist-packages/"
find "$pkg/usr/lib/python3/dist-packages" -type d -name __pycache__ -prune -exec rm -r {} +
find "$pkg/usr/lib/python3/dist-packages" -type f -name '*.pyc' -delete
cat > "$pkg/usr/bin/svlang" <<'PY'
#!/usr/bin/python3
from svlang.cli import main
raise SystemExit(main())
PY
chmod 755 "$pkg/usr/bin/svlang"
gzip -n -9c data/man/svlang.1 > "$pkg/usr/share/man/man1/svlang.1.gz"
for manfile in man/*/svlang.1; do
  [ -f "$manfile" ] || continue
  lang=$(basename "$(dirname "$manfile")")
  [ "$lang" = en ] && continue
  install -d "$pkg/usr/share/man/$lang/man1"
  gzip -n -9c "$manfile" > "$pkg/usr/share/man/$lang/man1/svlang.1.gz"
done
cat > "$pkg/DEBIAN/control" <<CONTROL
Package: svlang
Version: $version
Architecture: all
Maintainer: Daniel Nylander <daniel@danielnylander.se>
Depends: python3 (>= 3.10), python3-fluent-syntax (>= 0.19)
Provides: python3-svlang (= $version)
Breaks: python3-svlang (<< 0.3.6)
Replaces: python3-svlang (<< 0.3.6)
Section: text
Priority: optional
Homepage: https://github.com/yeager/svlang
Description: Swedish NLP toolkit for translators
 svlang checks Swedish text for svengelska, consistency issues,
 compound word errors, and readability.
CONTROL
dpkg-deb --build --root-owner-group "$pkg" "svlang_${version}_all.deb"
