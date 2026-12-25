#!/bin/bash
# everything the forge needs, in a fresh workspace. Under a minute.
pip install -q bpy fastembed opencv-python-headless numpy playwright xatlas scipy trimesh embreex rtree --break-system-packages 2>/dev/null || pip install -q bpy fastembed opencv-python-headless numpy playwright
mkdir -p "${FORGE_TMP:-/tmp/forge}/dl" "${FORGE_TMP:-/tmp/forge}/scan"; (mkdir -p ../enc && cd ../enc && npm i --silent meshoptimizer@1.3.0 >/dev/null 2>&1); echo "ready: python3 forge.py"
