@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_004"
set LOG=RUN_TRIAL004_CONSOLE.log
if exist ATTEMPT_STARTED.json (echo ALREADY_ATTEMPTED_NO_RUN & timeout /t 8 >nul & goto :eof)
if exist "%LOG%" (echo ALREADY_STARTED_NO_RUN & timeout /t 8 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
py -3 --version >> "%LOG%" 2>&1
py -3 -B run_authorized_once.py --run-once 44a90fe541e1dc03e68383c306a690ad34745ad7f5d2d7b6a3c117bd4fc1ca35 "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\en_trial004_binding_review_001\REVIEW_BINDING.json" e8171fd8797a0f5497f8bfdcd74285f1d21be60545ea3bbb3b4e8b9362100855 >> "%LOG%" 2>&1
echo RUN_EXIT=%ERRORLEVEL% >> "%LOG%"
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 8 >nul
