@echo off
rem Windows : installe ce qu'il faut la premiere fois, puis ouvre l'application.
rem Double-clique sur ce fichier, ou tape lancer.bat dans un terminal ouvert dans ce dossier.
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY goto pas_de_python
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul || goto pas_de_python

rem On reinstalle seulement si la liste des bibliotheques a change.
fc /b requirements.txt .venv\pret >nul 2>nul && goto lancer
echo J'installe les bibliothèques dans ce dossier. Cela peut prendre plusieurs minutes, sans rien afficher...
if not exist .venv\Scripts\python.exe %PY% -m venv .venv || goto echec
.venv\Scripts\python.exe -m pip install -q -r requirements.txt || goto echec
copy /y requirements.txt .venv\pret >nul
goto lancer

:echec
echo L'installation n'est pas complète. Copie le message ci-dessus à Claude.
.venv\Scripts\python.exe -c "import fastapi, uvicorn, pandas, sklearn" >nul 2>nul || goto fin
echo L'application s'ouvre quand même, mais certaines leçons peuvent ne pas marcher.

:lancer
.venv\Scripts\python.exe app.py %*
goto fin

:pas_de_python
echo Il faut Python 3.9 ou plus récent, de préférence 3.11 ou 3.12 : https://www.python.org/downloads/
echo Pendant l'installation, coche la case « Add python.exe to PATH ».

:fin
pause
