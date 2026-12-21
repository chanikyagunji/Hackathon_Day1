@echo off
REM Windows: edit the password below, then double-click or run run_all.bat
set MYSQL_USER=root
set MYSQL_PASSWORD=root
cd /d %~dp0scripts
if not exist ..\data\raw\sales.csv python 00_generate_data.py
python 01_profile.py
python 02_clean.py
python 03_load_dwh.py
python 04_run_sql.py
python 05_validate.py
python 06_dashboard.py
python 07_diagrams.py
pause
