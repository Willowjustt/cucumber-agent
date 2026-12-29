@echo off
chcp 65001 >nul 2>&1
setlocal

set PY=D:\yolo\envs\cucumber-yolo\python.exe
set DIR=%~dp0

echo ============================================
echo   黄瓜病害对照实验 - B/C组API调用 + 评价
echo   （A组已完成，191样本，176/191正确）
echo ============================================
echo.

echo [1/3] B/C组 API调用（共382次，预计30-40分钟）...
echo      支持中断恢复，可随时Ctrl+C后重新运行
"%PY%" "%DIR%experiment\run_group_bc.py" --group both
if errorlevel 1 goto :error
echo.

echo [2/3] 评价...
"%PY%" "%DIR%experiment\evaluate.py"
if errorlevel 1 goto :error
echo.

echo [3/3] 生成报告...
"%PY%" "%DIR%experiment\generate_report.py"
if errorlevel 1 goto :error
echo.

echo ============================================
echo   全部完成！结果在 experiment\output\ 目录
echo   report.md / per_sample_results.csv / metrics.json
echo ============================================
goto :end

:error
echo.
echo *** 执行出错，请检查上方输出 ***

:end
pause