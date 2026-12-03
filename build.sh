#!/bin/sh
# Convert a jupytext percent script to a notebook and execute it in place.
set -e
cd "$(dirname "$0")/notebooks"
../.venv/bin/jupytext --quiet --to ipynb "$1.py"
../.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1200 "$1.ipynb"
