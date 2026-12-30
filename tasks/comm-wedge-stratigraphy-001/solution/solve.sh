#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"later":[22,49,18,66,54,13,39,62,39,37,10,60,50,42,39,49,9,15,8,17,25,64,67,30,55,7,59,15,54,20,62,31,15,34,30,7,26,23,43,30,49,14,32,64,12,51,39,52,59,55,64,16,18,21,27,50,49,47,52,10,49,16,24,47,57,12,17]}
REFERENCE_JSON
