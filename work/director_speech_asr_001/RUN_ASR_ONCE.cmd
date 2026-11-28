@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\director_speech_asr_001"
set LOG=RUN_ASR_001.log
set PY="G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_asr_tooling_001\venv\Scripts\python.exe"
if exist "%LOG%" (echo ALREADY_RUN & timeout /t 5 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
%PY% --version >> "%LOG%" 2>&1
echo === extract and decode (read-only ISO) === >> "%LOG%"
start /b /belownormal /wait "" %PY% -B run_asr.py prepare >> "%LOG%" 2>&1
if errorlevel 1 (echo PREPARE_FAILED >> "%LOG%" & goto end)
echo === large-v3 === >> "%LOG%"
start /b /belownormal /wait "" %PY% -B run_asr.py infer large-v3 >> "%LOG%" 2>&1
echo === medium.en === >> "%LOG%"
start /b /belownormal /wait "" %PY% -B run_asr.py infer medium.en >> "%LOG%" 2>&1
echo === summarize === >> "%LOG%"
%PY% -B run_asr.py summarize >> "%LOG%" 2>&1
:end
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
pause
