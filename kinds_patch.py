#!/usr/bin/env python3
"""Post-process the usdGenSchema output for a codeless USDS plugin.

Two jobs, both of which have to happen after every regeneration:

1. Fix the cmake placeholders usdGenSchema leaves in plugInfo.json when
   skipCodeGeneration is set. This is a long-standing bug; without the fix
   the plugin will not load.

2. Register the USDS custom Kinds. Kind is extensible via plugInfo, and
   registering show/sequence/shot/element means model-hierarchy traversal
   (UsdPrim.IsModel, Usd.PrimIsModel predicates, usdview's model filtering)
   works on USDS scenes for free.

Usage:  python3 kinds_patch.py dst/plugInfo.json
"""
import json
import sys

KINDS = {
    "show":     {"baseKind": "assembly"},
    "sequence": {"baseKind": "assembly"},
    "shot":     {"baseKind": "assembly"},
    "element":  {"baseKind": "component"},
}


def main(path: str) -> None:
    raw = open(path).read()

    # 1. placeholder fix
    for placeholder in ("@PLUG_INFO_LIBRARY_PATH@",
                        "@PLUG_INFO_RESOURCE_PATH@",
                        "@PLUG_INFO_ROOT@"):
        raw = raw.replace(f'"{placeholder}"', '"."')

    # strip the leading comment block so json can parse it
    body = "\n".join(l for l in raw.splitlines() if not l.lstrip().startswith("#"))
    data = json.loads(body)

    # 2. kind registration
    for plugin in data["Plugins"]:
        plugin.setdefault("Info", {})["Kinds"] = KINDS

    with open(path, "w") as fh:
        json.dump(data, fh, indent=4, sort_keys=True)
    print(f"patched {path}: placeholders fixed, {len(KINDS)} kinds registered")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dst/plugInfo.json")
