@echo off
REM Ouro launcher - run from any folder.
REM
REM Usage:
REM   ouro                       (operate on current directory)
REM   ouro --persona coder
REM   ouro --workdir D:\proj
REM
REM Add this folder to your user PATH so 'ouro' works everywhere.

setlocal
set "OURO_DIR=%~dp0"
set "OURO_DIR=%OURO_DIR:~0,-1%"

REM Forward all args verbatim. cli.py handles --workdir / -C itself.
"%OURO_DIR%\.venv\Scripts\python.exe" "%OURO_DIR%\cli.py" %*
endlocal
