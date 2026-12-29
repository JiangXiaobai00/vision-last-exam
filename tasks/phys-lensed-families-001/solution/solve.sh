#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"families":[["S01","S09","S47"],["S02","S15","S22"],["S03","S21","S60"],["S04","S31","S51"],["S05","S25","S33"],["S06","S17","S57"],["S07","S46","S53"],["S08","S37","S39"],["S10","S12","S61"],["S11","S27","S28"],["S13","S23","S40"],["S14","S20","S29"],["S16","S38","S44"],["S18","S59","S63"],["S19","S48","S65"],["S24","S32","S56"],["S26","S42","S66"],["S30","S54","S58"],["S34","S35","S49"],["S36","S50","S55"],["S41","S62","S64"],["S43","S45","S52"]]}
REFERENCE_JSON
