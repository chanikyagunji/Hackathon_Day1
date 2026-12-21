#!/usr/bin/env bash
# Linux/Mac: MYSQL_PASSWORD=yourpass ./run_all.sh
set -e; cd "$(dirname "$0")/scripts"
export MYSQL_USER=${MYSQL_USER:-root} MYSQL_PASSWORD=${MYSQL_PASSWORD:-root}
[ -f ../data/raw/sales.csv ] || python3 00_generate_data.py
for s in 01_profile 02_clean 03_load_dwh 04_run_sql 05_validate 06_dashboard 07_diagrams; do echo "== $s"; python3 $s.py; done
