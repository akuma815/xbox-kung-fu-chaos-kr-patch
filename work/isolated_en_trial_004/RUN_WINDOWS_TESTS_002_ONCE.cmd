@echo off
setlocal
cd /d "G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_en_trial_004"
set LOG=WINDOWS_TEST_RESULTS_002.txt
if exist "%LOG%" (echo ALREADY_RUN & timeout /t 5 >nul & goto :eof)
echo START %DATE% %TIME% > "%LOG%"
py -3 --version >> "%LOG%" 2>&1
py -3 -B -m unittest -v test_binding test_diagnostics test_en_chain test_entry_probe test_launch_budget test_owned_integration test_owner_orchestration test_probe test_provenance test_zero_progress test_chain_zero_progress test_txd_phase >> "%LOG%" 2>&1
echo TEST_EXIT=%ERRORLEVEL% >> "%LOG%"
echo END %DATE% %TIME% >> "%LOG%"
echo Done. This window can be closed.
timeout /t 5 >nul
