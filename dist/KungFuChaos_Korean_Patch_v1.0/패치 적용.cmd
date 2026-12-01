@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"

set "PATCH=KungFuChaos_KR_v1.0.xdelta"
set "OUT=Kung Fu Chaos (Korean v1.0).iso"
set "SRC=%~1"
if not defined SRC set "SRC=Kung Fu Chaos (USA, Asia) (En,Fr,De).iso"

echo ============================================================
echo  Kung Fu Chaos 한국어 패치 v1.0
echo ============================================================
echo.

if not exist "%PATCH%" goto nopatch
if not exist "xdelta3.exe" goto noxdelta
if not exist "%SRC%" goto nosrc
if exist "%OUT%" goto outexists

echo [1/3] 원본 ISO 확인 중... (1~2분 걸립니다)
powershell -NoProfile -ExecutionPolicy Bypass -Command "if ((Get-FileHash -Algorithm SHA256 -LiteralPath $env:SRC).Hash -ne '3056E92C978ABE7A3473B1F4D2833F00437C689690C853487583D74F1C8680F2') { exit 1 }"
if errorlevel 1 goto badsrc

echo [2/3] 패치 적용 중...
"%~dp0xdelta3.exe" -d -s "%SRC%" "%~dp0%PATCH%" "%~dp0%OUT%"
if errorlevel 1 goto failed

echo [3/3] 결과 확인 중... (1~2분 걸립니다)
powershell -NoProfile -ExecutionPolicy Bypass -Command "if ((Get-FileHash -Algorithm SHA256 -LiteralPath $env:OUT).Hash -ne '6C79B1FD4AE186759A192EA50E33CABF8A83FD18AE49F8DFEB95253A3FADDE46') { exit 1 }"
if errorlevel 1 goto badout

echo.
echo 완료되었습니다.
echo 만들어진 파일: "%~dp0%OUT%"
echo 원본 ISO는 바뀌지 않았습니다.
goto end

:nopatch
echo 오류: "%PATCH%" 파일이 이 폴더에 없습니다. 배포 파일을 모두 같은 폴더에 풀어 주세요.
goto end

:noxdelta
echo 오류: "xdelta3.exe" 파일이 이 폴더에 없습니다. 배포 파일을 모두 같은 폴더에 풀어 주세요.
goto end

:nosrc
echo 오류: 원본 ISO를 찾을 수 없습니다.
echo  - 원본 ISO를 이 파일(패치 적용.cmd) 위로 끌어다 놓거나,
echo  - 원본 ISO를 이 폴더에 "Kung Fu Chaos (USA, Asia) (En,Fr,De).iso" 이름으로 두고 다시 실행하세요.
goto end

:outexists
echo 오류: "%OUT%" 파일이 이미 있습니다. 지우거나 다른 곳으로 옮긴 뒤 다시 실행하세요.
goto end

:badsrc
echo 오류: 원본 ISO가 이 패치가 지원하는 판과 다릅니다.
echo 지원하는 원본의 크기와 해시는 "사용 안내.txt"에 있습니다.
goto end

:failed
echo 오류: 패치 적용에 실패했습니다. 디스크 여유 공간(약 3.5GB)을 확인하세요.
if exist "%OUT%" del "%OUT%"
goto end

:badout
echo 오류: 만들어진 ISO의 해시가 맞지 않습니다. 파일을 지우고 다시 시도하세요.
goto end

:end
echo.
pause
