#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"Q01":[170,16],"Q02":[168,24],"Q03":[168,24],"Q04":[128,12],"Q05":[129,6],"Q06":[128,13],"Q07":[135,4],"Q08":[170,2],"Q09":[135,0],"Q10":[131,0],"Q11":[165,7],"Q12":[164,12],"Q13":[134,6],"Q14":[130,0],"Q15":[172,13],"Q16":[139,9],"Q17":[139,9],"Q18":[135,4],"Q19":[134,4],"Q20":[132,10],"Q21":[133,4],"Q22":[134,0],"Q23":[134,10],"Q24":[129,0]}
REFERENCE_JSON
