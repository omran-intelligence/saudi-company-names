#!/usr/bin/env bash
# Copy the package into the Space bundle: index.html loads it in the browser with Pyodide.
# Run after any change under src/saudi_company_names/.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$here/saudi_company_names"
cp -r "$here/../src/saudi_company_names" "$here/saudi_company_names"
find "$here/saudi_company_names" -name '__pycache__' -type d -prune -exec rm -rf {} +
echo "synced $(ls "$here/saudi_company_names" | tr '\n' ' ')"
