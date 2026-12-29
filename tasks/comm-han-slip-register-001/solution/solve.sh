#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"order":[32,18,27,29,31,39,23,26,11,35,2,33,38,20,22,28,17,9,19,6,36,13,41,24,3,7,34,8,16,42,15,40,4,12,37,14,21,5,30,10,25,1],"turn":[180,0,0,180,180,180,0,0,180,180,180,0,180,0,180,180,0,180,180,180,0,0,180,180,0,0,180,0,180,0,180,0,180,180,180,180,180,0,0,0,0,180]}
REFERENCE_JSON
