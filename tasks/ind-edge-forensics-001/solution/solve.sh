#!/bin/bash
set -eu
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'GOLD'
{"fields": {"site_01": "A", "site_02": "A", "site_03": "F", "site_04": "F", "site_05": "C", "site_06": "A", "site_07": "A", "site_08": "P", "site_09": "A", "site_10": "A", "site_11": "F", "site_12": "A", "site_13": "F", "site_14": "A", "site_15": "A", "site_16": "A", "site_17": "C", "site_18": "F", "site_19": "P", "site_20": "A", "site_21": "F", "site_22": "A"}}
GOLD
