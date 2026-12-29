#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"S01":[23,0,0,2],"S02":[13,1,0,2],"S03":[18,0,-1,2],"S04":[12,1,1,-1],"S05":[3,0,2,-2],"S06":[14,2,1,-1],"S07":[26,1,2,0],"S08":[17,2,2,-2],"S09":[2,1,-1,-2],"S10":[4,1,-1,-1],"S11":[25,1,0,2],"S12":[6,0,-1,-1],"S13":[24,0,2,2],"S14":[8,0,1,2],"S15":[16,0,1,2],"S16":[7,0,-1,-1]}
REFERENCE_JSON
