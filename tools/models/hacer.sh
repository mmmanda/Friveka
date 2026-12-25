#!/bin/bash
# bash hacer.sh <id> [rapido]  -> construye el modelo y saca vista.png, detalle.png y tecnica.png en $TALLER/<id>/
D="$(cd "$(dirname "$0")" && pwd)"; S=/tmp/claude-0/s/874301402137/scratchpad; export TALLER="${TALLER:-$S/taller}"; PY="${BLENDER_PY:-$S/blender/venv/bin/python}"
timeout 400 "$PY" "$D/hacer.py" "$@" 2>&1 | grep -v -i 'draco\|DeprecationWarning\|Baking map\|^$\|^Info:\|warnings.warn\|use_nodes'
[ ${PIPESTATUS[0]} -eq 0 ] && (cd "$S" && timeout 120 node "$D/visor.js" "$1")
