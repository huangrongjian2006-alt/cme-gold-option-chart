import pandas as pd

# --- 配置区域 ---
# 只需要修改这里的变量，即可提取不同日期或文件的数据

# 1. 设置你想要查找的目标日期关键词
#    例如，如果想查找 'OCT 02' 的数据, 只需将下一行改为: TARGET_DATE_KEYWORD = 'OCT 02'
TARGET_DATE_KEYWORD = 'FEB 26'

# 2. 定义输入和输出文件名
INPUT_FILENAME = 'VoiDetailsForProduct.xls'
OUTPUT_FILENAME = 'output.xlsx'  # 推荐使用现代的 .xlsx 格式

# --- 函数定义 (无需修改) ---
def find_data_block(df, start_keyword):
    """
    在一个 DataFrame 中查找并提取由特定关键词开始，到 "TOTALS" 结束的数据块。
    （此函数与之前版本完全相同，无需修改）
    """
    try:
        df[0] = df[0].astype(str)
        start_indices = df.index[df[0] == start_keyword].tolist()
        if not start_indices:
            print(f"警告：在文件中未找到关键词 '{start_keyword}'。")
            return pd.DataFrame()
        
        start_index = start_indices[0]
        header_row_index = start_index + 1
        headers = df.iloc[header_row_index].dropna().tolist()
        data_start_row = header_row_index + 1
        totals_indices = df.index[(df[0] == 'TOTALS') & (df.index > start_index)].tolist()
        if not totals_indices:
            print(f"警告：在 '{start_keyword}' 之后未找到 'TOTALS' 结束行。")
            return pd.DataFrame()
            
        end_index = totals_indices[0]
        data_block = df.iloc[data_start_row:end_index].copy()
        data_block = data_block.iloc[:, :len(headers)]
        data_block.columns = headers
        data_block = data_block.reset_index(drop=True)
        return data_block
    except Exception as e:
        print(f"处理 '{start_keyword}' 时发生错误: {e}")
        return pd.DataFrame()

# --- 主程序 (已使用配置变量) ---
try:
    # 根据配置自动生成完整的搜索关键词
    calls_keyword = f"{TARGET_DATE_KEYWORD} Calls"
    puts_keyword = f"{TARGET_DATE_KEYWORD} Puts"

    # 读取 .xls 文件需要 'xlrd' 引擎
    print(f"正在读取文件 '{INPUT_FILENAME}'...")
    raw_df = pd.read_excel(INPUT_FILENAME, header=None, engine='xlrd')

    # 使用生成的关键词提取数据
    print(f"正在提取 '{calls_keyword}' 数据...")
    calls_data = find_data_block(raw_df, calls_keyword)

    print(f"正在提取 '{puts_keyword}' 数据...")
    puts_data = find_data_block(raw_df, puts_keyword)

    # 检查是否成功提取到任何数据
    if calls_data.empty and puts_data.empty:
        print(f"\n未能从文件中提取到任何关于 '{TARGET_DATE_KEYWORD}' 的有效数据，未生成输出文件。")
    else:
        # 使用 ExcelWriter 将多个 DataFrame 写入到同一个 Excel 文件的不同工作表
        # 写入 .xlsx 文件时，pandas 默认使用 openpyxl 引擎
        with pd.ExcelWriter(OUTPUT_FILENAME) as writer:
            if not calls_data.empty:
                calls_data.to_excel(writer, sheet_name='call', index=False)
                print("成功将 'Calls' 数据写入到 'call' 工作表。")
            
            if not puts_data.empty:
                puts_data.to_excel(writer, sheet_name='put', index=False)
                print("成功将 'Puts' 数据写入到 'put' 工作表。")
        
        print(f"\n处理完成！结果已保存至文件：'{OUTPUT_FILENAME}'")

except FileNotFoundError:
    print(f"错误：输入文件 '{INPUT_FILENAME}' 未找到。请确保该文件与 Python 脚本在同一个目录下。")
except Exception as e:
    print(f"处理过程中发生了一个意料之外的错误: {e}")