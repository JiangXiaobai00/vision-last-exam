#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"C01":[3,13],"C02":[3,13],"C03":[2,2],"C04":[3,15],"C05":[5,26],"C06":[5,18],"C07":[6,31],"C08":[5,18],"C09":[7,35],"C10":[3,16],"C11":[7,36],"C12":[5,42],"C13":[7,42],"C14":[3,16],"C15":[5,21],"C16":[7,37],"C17":[4,44],"C18":[4,17],"C19":[5,18],"C20":[2,13],"C21":[5,22],"C22":[6,30],"C23":[5,20],"C24":[3,12]}
REFERENCE_JSON
