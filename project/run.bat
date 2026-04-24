@echo off
chcp 65001 > nul
title 旅游智能体API服务器
echo ========================================
echo   旅游智能体API服务器启动脚本
echo ========================================
echo.
echo 正在启动服务器...
echo.

REM 检查Python是否可用
python --version > nul 2>&1
if errorlevel 1 (
    echo 错误: 找不到 Python！
    echo 请确保 Python 已安装并添加到 PATH 环境变量
    pause
    exit /b 1
)

REM 运行服务器
echo 启动服务器（按Ctrl+C停止）...
echo 接口文档: http://localhost:8080/docs
echo 健康检查: http://localhost:8080/health
echo.

python app.py

if errorlevel 1 (
    echo.
    echo 服务器启动失败，请检查上面的错误信息
    pause
)
