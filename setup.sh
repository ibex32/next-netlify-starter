#!/bin/bash
# everything the forge needs, in a fresh workspace. Under a minute.
pip install -q bpy fastembed opencv-python-headless numpy playwright --break-system-packages 2>/dev/null || pip install -q bpy fastembed opencv-python-headless numpy playwright
mkdir -p "${FORGE_TMP:-/tmp/forge}/dl" "${FORGE_TMP:-/tmp/forge}/scan"; echo "ready: python3 forge.py"
