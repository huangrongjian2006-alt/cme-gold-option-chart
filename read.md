# 期权数据分析工具 - 一键运行指南

本工具可以一键完成从原始数据提取到生成交互式图表的全部流程。

---

### 首次使用：环境准备

在您第一次运行本工具前，请确保您的电脑已完成以下配置。**(此步骤只需操作一次)**

1.  **安装 Python**:
    *   访问 [python.org](https://www.python.org/downloads/) 下载并安装。
    *   **重要**: 安装时，请务必勾选 `Add Python to PATH` 选项。

2.  **安装依赖库**:
    *   打开命令行工具 (在 Windows 搜索栏输入 `cmd` 并回车)。
    *   复制并运行以下命令，一次性安装所有必需的库：
    ```bash
    pip install pandas xlrd openpyxl pyecharts
    ```

---

### 日常使用：一键运行

1.  **准备文件**:
    *   确保以下 **4 个文件** 全部位于同一个文件夹内：
      *   `data-transform.py`
      *   `newdata-analysis.py`
      *   `运行.bat`
      *   `VoiDetailsForProduct.xls` (您的原始数据文件)

2.  **修改分析日期**:
    *   如果需要分析不同日期的数据，请用记事本或任何文本编辑器打开 `data-transform.py` 文件。
    *   在文件顶部找到 `TARGET_DATE_KEYWORD` 变量，将其值修改为您想要分析的日期。
      ```python
      # --- 配置区域 ---
      TARGET_DATE_KEYWORD = 'SEP 25' # <-- 修改这里为你需要的日期
      ```

3.  **执行**:
    *   **双击 `运行.bat` 文件**。
    *   一个黑色窗口将会出现，并自动按顺序执行所有步骤。

---

### 查看结果

*   当程序运行完毕后，**会自动使用您的默认浏览器打开 `期权分析结果.html` 文件**。
*   您现在可以查看和交互分析图表了。