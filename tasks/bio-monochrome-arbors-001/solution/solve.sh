#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"owners":[1,2,3,4,5,6,3,8,9,10,9,9,10,9,9,6,4,5,3,1,21,21,6,6,21,21,27,5,29,5,4,6,5,2,27,10,27,27,29,5,10,6,27,1,2,27,4,27,1,21,10,3,29,2,5,8,3,9,5,9,21,6,1,29,3,10,2,2,29,2,8,8,4,10,8,21,4,8,29,8,3,21,27]}
REFERENCE_JSON
