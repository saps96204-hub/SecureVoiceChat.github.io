python -m pip install cryptography pygame#!/usr/bin/env pwsh

Write-Host ""
Write-Host "========================================"
Write-Host "Secure Voice Chat - Flask Server"
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Kiểm tra Python
Write-Host "[INFO] Kiểm tra Python..." -ForegroundColor Cyan
$pythonCheck = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Python không được cài đặt!" -ForegroundColor Red
    Write-Host "Vui lòng cài đặt Python 3.9+" -ForegroundColor Red
    Read-Host "Nhấn Enter để thoát"
    exit 1
}

Write-Host "[OK] $pythonCheck" -ForegroundColor Green

# Cài đặt dependencies
Write-Host "[INFO] Cài đặt dependencies..." -ForegroundColor Cyan
pip install -q flask==2.3.2 cryptography==41.0.0 pygame==2.2.0

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Không thể cài đặt dependencies!" -ForegroundColor Red
    Read-Host "Nhấn Enter để thoát"
    exit 1
}

Write-Host "[OK] Dependencies cài đặt xong" -ForegroundColor Green
Write-Host ""
Write-Host "[SUCCESS] Đang khởi động server..." -ForegroundColor Green
Write-Host "[INFO] Truy cập: http://localhost:5001" -ForegroundColor Cyan
Write-Host ""
Write-Host "Nhấn Ctrl+C để dừng server" -ForegroundColor Yellow
Write-Host ""

# Chạy server
python server.py
