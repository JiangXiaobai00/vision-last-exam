#!/bin/bash
set -eu
# Frozen reference replay. See derivation.md for the solution procedure.
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'REFERENCE_JSON'
{"B":[103,104,107,102,109,106,108,105,101],"C":[301,107,303,101,102,108,105,106,109,310],"D":[106,101,103,109,301,102,108,105,310,107,303],"E":[106,105,107,109,101,506,102,508],"F":[107,109,101,106,506,102,508,105]}
REFERENCE_JSON
