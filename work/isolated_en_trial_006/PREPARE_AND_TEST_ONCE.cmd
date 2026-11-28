@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_006"
set LOG=PREPARE_AND_TEST_001.log
if exist "%LOG%" (echo ALREADY_RUN & timeout /t 5 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
set PYEXE=
where py >> "%LOG%" 2>&1 && set PYEXE=py -3
if not defined PYEXE where python >> "%LOG%" 2>&1 && set PYEXE=python
if not defined PYEXE (echo NO_PYTHON >> "%LOG%" & goto end)
%PYEXE% --version >> "%LOG%" 2>&1
%PYEXE% -c "import sys,hashlib,tomllib;assert sys.version_info>=(3,11)" >> "%LOG%" 2>&1 || (echo PYTHON_TOO_OLD_NO_COPY >> "%LOG%" & goto end)
if exist instance (echo INSTANCE_ALREADY_EXISTS_NO_COPY >> "%LOG%" & goto end)
echo === prepare_fresh_assets.py === >> "%LOG%"
%PYEXE% -B prepare_fresh_assets.py >> "%LOG%" 2>&1
if errorlevel 1 (echo PREPARE_FAILED >> "%LOG%" & goto end)
echo PREPARE_EXIT=0 >> "%LOG%"
echo === finalize_readiness.py === >> "%LOG%"
%PYEXE% -B finalize_readiness.py >> "%LOG%" 2>&1
if errorlevel 1 (echo FINALIZE_FAILED >> "%LOG%" & goto end)
echo === windows tests === >> "%LOG%"
%PYEXE% -B -m unittest -v test_binding test_diagnostics test_en_chain test_entry_probe test_launch_budget test_owned_integration test_owner_orchestration test_probe test_provenance test_zero_progress test_chain_zero_progress test_txd_phase test_frame_trace >> "%LOG%" 2>&1
echo TEST_EXIT=%ERRORLEVEL% >> "%LOG%"
:end
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 5 >nul
