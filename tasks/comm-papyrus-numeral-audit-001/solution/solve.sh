#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"balance":[11,2,1,1,0,2,1,1,6,1,1,1,-1,0,2,0,0,-4,-5,3,-4,-2,4,1,0,0,2,5,1,1,0,0,0]}
REFERENCE_JSON
