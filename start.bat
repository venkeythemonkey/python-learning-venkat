@echo off
cd /d "%~dp0"
echo Open http://127.0.0.1:5050/
py -3 -m http.server 5050 --bind 127.0.0.1 --directory site
