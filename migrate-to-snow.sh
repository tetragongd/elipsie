#!/usr/bin/env bash
set -euo pipefail

# 1. Rename packages/snow/ze -> packages/snow/sz
if [ -f "packages/snow/ze" ]; then
    git mv packages/snow/ze packages/snow/sz 2>/dev/null || mv packages/snow/ze packages/snow/sz
fi

# 2. Rename packages/snow directory -> packages/snow
if [ -d "packages/snow" ]; then
    git mv packages/snow packages/snow 2>/dev/null || mv packages/snow packages/snow
fi

# 3. Rename any remaining *ze* files (like ze.py) -> *sz*
find packages -depth -name '*ze*' | while read -r path; do
    dir=$(dirname "$path")
    base=$(basename "$path")
    newbase="${base//ze/sz}"
    if [ "$base" != "$newbase" ]; then
        git mv "$path" "$dir/$newbase" 2>/dev/null || mv "$path" "$dir/$newbase"
    fi
done

# 4. Update shebangs to #!/usr/bin/env snow, paths, and .sz -> .sz across all files
find . -type f -not -path '*/.git/*' -exec sed -i \
  -e '1s|^#!.*snow.*|#!/usr/bin/env snow|' \
  -e 's|#!/usr/bin/env snow|#!/usr/bin/env snow|g' \
  -e 's|#!/usr/bin/env snow|#!/usr/bin/env snow|g' \
  -e 's|/etc/snow|/etc/snow|g' \
  -e 's|Snow|Snow|g' \
  -e 's|snow|snow|g' \
  -e 's|\.sz\b|.sz|g' \
  -e 's|val\.sz|val.sz|g' {} +

echo "Renamed packages/snow/ze -> packages/snow/sz and updated all shebangs to #!/usr/bin/env snow!"
