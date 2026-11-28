@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_003"
set LOG=RUN_TRIAL003_CONSOLE.log
if exist ATTEMPT_STARTED.json (echo ALREADY_ATTEMPTED_NO_RUN & timeout /t 8 >nul & goto :eof)
if exist "%LOG%" (echo ALREADY_STARTED_NO_RUN & timeout /t 8 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
py -3 --version >> "%LOG%" 2>&1
py -3 -B run_authorized_once.py --run-once 5d9b049c14d361969128abecc48d64fe6b0fc0a11f3837f6b1284d86445e25e2 "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\en_trial003_binding_review_001\REVIEW_BINDING.json" 589b63bfddd78a55158f3b3291ddce02fad5a32138944000684cb889f8ea492b >> "%LOG%" 2>&1
echo RUN_EXIT=%ERRORLEVEL% >> "%LOG%"
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 8 >nul
