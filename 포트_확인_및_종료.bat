@echo off
chcp 65001 >nul
echo ====================================
echo 포트 사용 현황 확인 및 종료
echo ====================================
echo.

echo 포트 8501~8505 사용 현황:
echo.
netstat -ano | findstr ":850"

echo.
echo.
echo Python 프로세스 목록:
tasklist | findstr python

echo.
echo.
echo 종료할 프로세스 ID를 입력하세요 (Enter로 전체 종료):
set /p pid=

if "%pid%"=="" (
    echo.
    echo 모든 Python 프로세스 종료 중...
    taskkill /F /IM python.exe
) else (
    echo.
    echo 프로세스 %pid% 종료 중...
    taskkill /F /PID %pid%
)

echo.
echo 완료!
pause

