@echo off
chcp 65001 >nul
echo ====================================
echo TRL OS 빠른 실행
echo ====================================
echo.

cd /d "%~dp0"

REM 기존 Python 프로세스 종료
echo 기존 프로세스 정리 중...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo TRL OS 실행 중...
echo 브라우저가 자동으로 열립니다.
echo.

python -m streamlit run app.py --server.port 8501

if errorlevel 1 (
    echo.
    echo 포트 8501 사용 중. 포트 8504로 시도...
    python -m streamlit run app.py --server.port 8504
    if errorlevel 1 (
        echo.
        echo 포트 8504도 사용 중. 포트 8505로 시도...
        python -m streamlit run app.py --server.port 8505
        if errorlevel 1 (
            echo.
            echo 모든 포트가 사용 중입니다. 포트충돌_해결.bat를 실행하세요.
            pause
        )
    )
)

pause

