#!/bin/bash
# Lists which AI tool connections on a computer hold keys. Prints setting NAMES, never their values.
PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
echo "== the made-up sample folder"; $PY audit.py sample-home
echo; echo "To check your own home folder: $PY audit.py"
