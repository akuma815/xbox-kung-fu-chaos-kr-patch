@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_006"
set LOG=RUN_TRIAL006_CONSOLE.log
if exist ATTEMPT_STARTED.json (echo ALREADY_ATTEMPTED_NO_RUN & timeout /t 8 >nul & goto :eof)
if exist "%LOG%" (echo ALREADY_STARTED_NO_RUN & timeout /t 8 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
py -3 --version >> "%LOG%" 2>&1
py -3 -B run_authorized_once.py --run-once 88a71c3b1163bbfc4b7e17447bb32d279cc07c2c65892b9b00361a7086ae973d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\en_trial006_binding_review_001\REVIEW_BINDING.json" 97f6fa13021954518ad1e25b888d69fc26f698b76bd4f8eec3e5fe42ccbb85f9 >> "%LOG%" 2>&1
echo RUN_EXIT=%ERRORLEVEL% >> "%LOG%"
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 8 >nul
