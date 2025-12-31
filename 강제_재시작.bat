@echo off
chcp 65001 >nul
echo ====================================
echo TRL OS 강제 재시작
echo ====================================
echo.

echo 모든 Python 및 Streamlit 프로세스 종료 중...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul

echo.
echo 5초 대기 중...
timeout /t 5 /nobreak >nul

cd /d "%~dp0"

echo.
echo TRL OS 실행 중...
python -m streamlit run app.py --server.port 8504

if errorlevel 1 (
    echo.
    echo 포트 8504 사용 중. 포트 8505로 시도...
    python -m streamlit run app.py --server.port 8505
)

pause

