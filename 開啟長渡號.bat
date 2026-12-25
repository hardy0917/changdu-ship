@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist web\dist\index.html goto run
pushd web
call npm install
call npm run build
popd
:run
node serve.mjs
pause
