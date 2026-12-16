#!/bin/sh
# Offline CI only; no network, installation, deployment or production ceremony execution.
set -eu
cd "$(dirname "$0")"
python3 -m compileall -q tcrp tests
python3 -m unittest discover -s tests -v
python3 -m tcrp rehearse
python3 -m tcrp report
python3 -m tcrp checklist
python3 -m tcrp live-evaluate
python3 -m tcrp validate-intake
python3 -m tcrp verify-audit
python3 -m tcrp build-bundle
python3 -m tcrp verify-bundle
