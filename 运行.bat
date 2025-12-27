chcp 65001
@echo off
rem 设置窗口标题，使其看起来更专业
title 期权分析工具

rem 清屏并显示欢迎信息
cls
echo ========================================================
echo        黄金期权数据分析与可视化工具 - 启动中
echo ========================================================
echo.

rem --- 步骤 1: 运行数据提取脚本 ---
echo [1/2] 正在从 VoiDetailsForProduct.xls 提取数据...
rem 调用 Python 解释器执行 data-transform.py
rem 这个脚本会读取 .xls 文件并生成 output.xlsx
python data-transform.py

rem 检查上一步是否成功生成了 output.xlsx 文件
if not exist output.xlsx (
    echo.
    echo 错误：数据提取失败！未能生成 output.xlsx 文件。
    echo 请检查 data-transform.py 的配置或原始文件是否存在问题。
    echo.
    pause
    exit
)


echo 数据提取成功，已生成 output.xlsx 文件！
echo.

python newdata-analysis.py


rem --- 完成 ---
echo ========================================================
echo   所有任务已成功完成！
echo ========================================================
echo.
echo 正在自动用浏览器打开结果文件: 期权分析结果.html
rem 使用 start 命令可以用默认程序打开文件，这里会自动打开浏览器
start “” "./期权分析结果.html"

echo.
echo   10s后关闭
timeout /t 10 /nobreak >nul