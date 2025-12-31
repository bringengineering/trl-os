@echo off
chcp 65001 >nul
echo ====================================
echo Bring Engineering TRL OS 실행
echo ====================================
echo.

REM 현재 스크립트 위치로 이동
cd /d "%~dp0"

echo 현재 위치: %CD%
echo.

echo 패키지 확인 중...
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo.
    echo 패키지 설치 중...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo 오류: 패키지 설치 실패
        echo Python이 설치되어 있는지 확인하세요.
        pause
        exit /b 1
    )
)

echo.
echo ====================================
echo TRL OS 실행 중...
echo ====================================
echo.
echo 브라우저가 자동으로 열립니다.
echo 종료하려면 Ctrl+C를 누르세요.
echo.

REM 기존 Python 프로세스 종료
echo 기존 프로세스 정리 중...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

python -m streamlit run app.py --server.port 8501

if errorlevel 1 (
    echo.
    echo 포트 8501이 사용 중입니다. 포트 8504로 시도합니다...
    python -m streamlit run app.py --server.port 8504
    if errorlevel 1 (
        echo.
        echo 포트 8504도 사용 중입니다. 포트 8505로 시도합니다...
        python -m streamlit run app.py --server.port 8505
        if errorlevel 1 (
            echo.
            echo 오류: Streamlit 실행 실패
            echo.
            echo 해결 방법:
            echo 1. D:\trl-os\강제_재시작.bat 실행 (추천)
            echo 2. 또는 D:\trl-os\포트충돌_해결.bat 실행
            echo 3. 작업 관리자에서 python.exe 프로세스 수동 종료
            pause
        )
    )
)

