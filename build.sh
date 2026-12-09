#!/usr/bin/env bash
# Build the codeless USDS schema plugin. No compiler required.
set -euo pipefail

# Point at wherever the base USD schemas live. For a pip `usd-core` install:
PXR=$(python3 -c "import pxr,os;print(os.path.dirname(pxr.__file__))")
export PXR_AR_DEFAULT_SEARCH_PATH="$PXR/pluginfo/usd/resources:$PXR/pluginfo/usdGeom/resources"

python3 "$PXR/Usd/usdGenSchema.py" schema.usda dst
python3 kinds_patch.py dst/plugInfo.json   # placeholder fix + Kind registration

echo
echo "Plugin built in ./dst — load it with:"
echo "  export PXR_PLUGINPATH_NAME=\$PWD/dst"
echo "or Plug.Registry().RegisterPlugins('\$PWD/dst') from Python."
