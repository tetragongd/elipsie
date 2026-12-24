#!/usr/bin/env bash
set -euo pipefail

# 1. Rename packages/elipsie/ze -> packages/elipsie/sz
if [ -f "packages/elipsie/ze" ]; then
    git mv packages/elipsie/ze packages/elipsie/sz 2>/dev/null || mv packages/elipsie/ze packages/elipsie/sz
fi

# 2. Rename packages/elipsie directory -> packages/snow
if [ -d "packages/elipsie" ]; then
    git mv packages/elipsie packages/snow 2>/dev/null || mv packages/elipsie packages/snow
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

# 4. Update shebangs to #!/usr/bin/env snow, paths, and .ze -> .sz across all files
find . -type f -not -path '*/.git/*' -exec sed -i \
  -e '1s|^#!.*elipsie.*|#!/usr/bin/env snow|' \
  -e 's|#!/usr/bin/env elipsie|#!/usr/bin/env snow|g' \
  -e 's|#!/usr/local/bin/elipsie|#!/usr/bin/env snow|g' \
  -e 's|/etc/elipsie|/etc/snow|g' \
  -e 's|ElipsiE|Snow|g' \
  -e 's|elipsie|snow|g' \
  -e 's|\.ze\b|.sz|g' \
  -e 's|val\.ze|val.sz|g' {} +

echo "Renamed packages/elipsie/ze -> packages/snow/sz and updated all shebangs to #!/usr/bin/env snow!"
