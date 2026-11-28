@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_005"
set LOG=RUN_TRIAL005_CONSOLE.log
if exist ATTEMPT_STARTED.json (echo ALREADY_ATTEMPTED_NO_RUN & timeout /t 8 >nul & goto :eof)
if exist "%LOG%" (echo ALREADY_STARTED_NO_RUN & timeout /t 8 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
py -3 --version >> "%LOG%" 2>&1
py -3 -B run_authorized_once.py --run-once d4d8928084487eb8727742720dfdc24d8928f455334230fd90c71e06b5a738fe "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\en_trial005_binding_review_001\REVIEW_BINDING.json" eda3e83b8bb9f8101f1ca618ae1805ed54b419c62618d5bd0dba14b54139c51f >> "%LOG%" 2>&1
echo RUN_EXIT=%ERRORLEVEL% >> "%LOG%"
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 8 >nul
