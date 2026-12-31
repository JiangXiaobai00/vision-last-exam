#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"offsets":[0,0,1,-6,-10,-8,8,-3,-2,-2,2,-15,-9,1,1,-11,-7,-6,-12,-15,-11,-3,0,-6,-10,-8,0,-5,2,-3,-11,-7,-8,-11,-14,1,-6,-6,-2,3,-5,-11,-10,-7,-11,-3,-6,-3,-6,-6,1,0,-7,0,6,1,-6]}
REFERENCE_JSON
