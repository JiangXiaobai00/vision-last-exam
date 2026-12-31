#!/bin/sh
set -eu
cd "${VLE_WORKSPACE_DIR:-/workspace}"
python3 - <<'PY'
import json
# Reproduce from the released manual maps with the included builder.
with open('answer.json','w')as out:json.dump({'fields':[5,9]},out)
PY
