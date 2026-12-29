#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"families":[["S01","S09","S20"],["S02","S32","S67"],["S03","S52","S83"],["S06","S29","S34"],["S08","S41","S74"],["S10","S82","S84"],["S11","S72","S77"],["S12","S40","S57"],["S14","S63","S70"],["S15","S81","S88"],["S17","S31","S66"],["S18","S85","S92"],["S22","S27","S80"],["S23","S79","S91"],["S24","S58","S65"],["S25","S35","S87"],["S26","S78","S93"],["S28","S45","S89"],["S30","S37","S64"],["S33","S68","S71"],["S43","S54","S61"],["S56","S69","S76"]]}
REFERENCE_JSON
