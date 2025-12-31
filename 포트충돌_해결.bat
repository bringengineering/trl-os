@echo off
chcp 65001 >nul
echo ====================================
echo 포트 충돌 해결
echo ====================================
echo.

echo 포트 8501, 8502, 8503을 사용하는 프로세스 확인 중...
netstat -ano | findstr ":8501 :8502 :8503"

echo.
echo Python 프로세스 종료 중...
taskkill /F /IM python.exe 2>nul

if errorlevel 1 (
    echo Python 프로세스가 없거나 이미 종료되었습니다.
) else (
    echo Python 프로세스가 종료되었습니다.
)

echo.
echo Streamlit 프로세스도 종료 중...
taskkill /F /FI "WINDOWTITLE eq Streamlit*" 2>nul

echo.
echo 3초 후 TRL OS를 실행합니다...
timeout /t 3 /nobreak >nul

cd /d "%~dp0"
python -m streamlit run app.py --server.port 8504

if errorlevel 1 (
    echo.
    echo 포트 8504도 사용 중입니다. 포트 8505로 시도합니다...
    python -m streamlit run app.py --server.port 8505
)

pause

