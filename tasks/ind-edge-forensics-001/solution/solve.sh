#!/bin/bash
set -eu
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'GOLD'
{"fields": {"field_01": "A", "field_02": "AF", "field_03": "C", "field_04": "P", "field_05": "PFAC", "field_06": "AAF", "field_07": "A", "field_08": "AFA", "field_09": "AAF", "field_10": "AFA"}}
GOLD
