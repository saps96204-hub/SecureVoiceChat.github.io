@echo off
echo.
echo ========================================
echo Secure Voice Chat - Flask Server
echo ========================================
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python không được cài đặt!
    echo Vui lòng cài đặt Python 3.9+
    pause
    exit /b 1
)

REM Cài đặt dependencies nếu chưa cài
echo [INFO] Kiểm tra dependencies...
pip install -q flask==2.3.2 cryptography==41.0.0 pygame==2.2.0

echo.
echo [SUCCESS] Đang khởi động server...
echo [INFO] Truy cập: http://localhost:5001
echo.
echo Nhấn Ctrl+C để dừng server
echo.

REM Chạy server
python server.py

pause
