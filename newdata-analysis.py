# -- coding: utf-8 --
"""
期权数据分析与可视化脚本

功能:
- 从 "output.xlsx" 文件中读取看涨(call)和看跌(put)期权数据。
- 清洗和合并数据，处理异常值和格式。
- 生成两个独立的期权对比图表（变量值 与 存量值）。
- 每个图表拥有独立的、功能齐全的工具箱。
- 为图表标签应用了特定的显示规则：
  - 变量值图表：只显示绝对值大于10的标签。
  - 存量值图表：只显示大于等于10的标签。
- 将图表渲染到 "期权分析结果.html" 文件中。
- 向HTML文件注入额外的交互功能，包括X轴动态调整和图表间的缩放联动。

使用方法:
- 确保已安装所需库: pip install pandas pyecharts openpyxl
- 将 "output.xlsx" 文件放置在与此脚本相同的目录中。
- 运行脚本: python <script_name>.py
- 在浏览器中打开生成的 "期权分析结果.html" 文件进行交互分析。
"""
import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Bar, Page
from pyecharts.commons.utils import JsCode

# ==============================================================================
# 1. 主逻辑编排 (High-Level Logic)
# ==============================================================================
def main():
    """
    程序的主入口和执行流程。
    """
    # --- 配置参数 ---
    excel_file = "output.xlsx"
    html_output_file = "期权分析结果.html"
    gold_price_column = "Strike"
    change_column = "Change"
    stock_column = "At Close"

    # --- 加载和处理数据 ---
    merged_df = load_and_process_data(excel_file, gold_price_column, change_column, stock_column)
    if merged_df is None or merged_df.empty:
        print("数据加载或处理失败，程序终止。")
        return

    # --- 生成图表对象 ---
    var_chart = create_combined_variable_chart(merged_df, gold_price_column, f"{change_column}_call", f"{change_column}_put")
    stock_chart = create_combined_stock_chart(merged_df, gold_price_column, f"{stock_column}_call", f"{stock_column}_put")

    # --- 渲染页面并注入交互功能 ---
    page = Page(layout=Page.SimplePageLayout)
    page.add(var_chart, stock_chart)
    page.render(html_output_file)
    print(f"图表已初步生成: {html_output_file}")

    # 提取原始金价数据，用于HTML中的JS交互
    original_gold_price_data = merged_df[gold_price_column]
    add_interactive_features_to_html(html_output_file, original_gold_price_data)

# ==============================================================================
# 2. 数据处理模块 (Data Processing Module)
# ==============================================================================
def load_and_process_data(excel_file, price_col, change_col, stock_col):
    """加载、清洗和合并Excel中的期权数据。"""
    try:
        call_df = pd.read_excel(excel_file, sheet_name="call", engine='openpyxl')
        put_df = pd.read_excel(excel_file, sheet_name="put", engine='openpyxl')
    except FileNotFoundError:
        print(f"错误: 必需的数据文件 '{excel_file}' 未在程序目录中找到。")
        return None
        
    # 统一数据清洗流程
    for df in [call_df, put_df]:
        df[price_col] = pd.to_numeric(df[price_col], errors='coerce')
        df[change_col] = pd.to_numeric(df[change_col], errors='coerce')
        # 清洗带逗号的数字字符串
        df[stock_col] = pd.to_numeric(df[stock_col].astype(str).str.replace(',', ''), errors='coerce')
        
    # 合并看涨和看跌数据
    merged_df = pd.merge(
        call_df[[price_col, change_col, stock_col]],
        put_df[[price_col, change_col, stock_col]],
        on=price_col,
        how='inner',
        suffixes=('_call', '_put')
    )
    
    # 清理空值并排序
    merged_df.dropna(inplace=True)
    merged_df.sort_values(by=price_col, inplace=True)
    
    if merged_df.empty:
        print("数据合并和清洗后为空，无法生成图表。")
        return None
        
    return merged_df

# ==============================================================================
# 3. 图表生成模块 (Chart Generation Module)
# ==============================================================================
def create_combined_variable_chart(df, x_axis_col, call_col, put_col):
    """创建期权变量值对比图表。"""
    # JS代码：用于工具箱按钮，切换标签的显示/隐藏状态
    js_code_toggle_label = JsCode(
        """function(ecModel, api) { var currentChart = echarts.getInstanceByDom(api.getDom()); var option = currentChart.getOption(); var newState = !(option.series[0].label && option.series[0].label.show); for (var i = 0; i < option.series.length; i++) { if (!option.series[i].label) { option.series[i].label = {}; } option.series[i].label.show = newState; } currentChart.setOption(option); }"""
    )
    
    # JS代码：用于格式化标签，只显示绝对值大于10的数值
    label_formatter = JsCode(
        "function(params) { if (Math.abs(params.value) > 10) { return params.value; } else { return ''; } }"
    )

    # 配置标签样式，应用上述的条件格式化规则
    label_style_opts = opts.LabelOpts(
        is_show=False, 
        position='top', 
        font_size=10, 
        color="black", 
        font_weight="bold",
        formatter=label_formatter
    )

    bar = (
        Bar(init_opts=opts.InitOpts(width="1250px", height="600px"))
        .add_xaxis(df[x_axis_col].astype(str).tolist())
        .add_yaxis("看涨变量", df[call_col].tolist(), bar_width=10, itemstyle_opts=opts.ItemStyleOpts(color="#377DD8"), label_opts=label_style_opts)
        .add_yaxis("看跌变量", df[put_col].tolist(), bar_width=10, itemstyle_opts=opts.ItemStyleOpts(color="#F44336"), label_opts=label_style_opts)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="期权变量值对比"),
            xaxis_opts=opts.AxisOpts(name="金价", axislabel_opts=opts.LabelOpts(rotate=45, font_size=8), interval=12),
            yaxis_opts=opts.AxisOpts(name="变量值"),
            datazoom_opts=[opts.DataZoomOpts(type_="slider"), opts.DataZoomOpts(type_="inside")],
            tooltip_opts=opts.TooltipOpts(trigger="axis", axis_pointer_type="cross"),
            toolbox_opts=opts.ToolboxOpts(is_show=True, feature={
                "dataZoom": {"show": True, "title": {"zoom": "区域缩放", "back": "缩放重置"}, "yAxisIndex": "none"},
                "saveAsImage": opts.ToolBoxFeatureSaveAsImageOpts(title="保存图片"),
                "restore": opts.ToolBoxFeatureRestoreOpts(title="重置"),
                "magicType": {"show": True, "type": ["line", "bar"], "title": {"line": "切换为折线图", "bar": "切换为柱状图"}},
                "myTool": { "title": "切换数值标签", "icon": "path://M6.7,22.9h10V25h-10z M6.7,17.4h16.7v2.1H6.7z M6.7,11.9h16.7v2.1H6.7z", "onclick": js_code_toggle_label },
            })
        )
    )
    return bar

def create_combined_stock_chart(df, x_axis_col, call_col, put_col):
    """创建期权存量值对比图表。"""
    # JS代码：用于工具箱按钮，切换标签的显示/隐藏状态
    js_code_toggle_label = JsCode(
        """function(ecModel, api) { var currentChart = echarts.getInstanceByDom(api.getDom()); var option = currentChart.getOption(); var newState = !(option.series[0].label && option.series[0].label.show); for (var i = 0; i < option.series.length; i++) { if (!option.series[i].label) { option.series[i].label = {}; } option.series[i].label.show = newState; } currentChart.setOption(option); }"""
    )

    # JS代码：用于格式化标签，只显示大于等于10的数值
    label_formatter = JsCode(
        "function(params) { if (params.value >= 10) { return params.value; } else { return ''; } }"
    )

    # 配置标签样式，应用上述的条件格式化规则
    label_style_opts = opts.LabelOpts(
        is_show=False, 
        position="top", 
        font_size=10, 
        color="black", 
        font_weight="bold",
        formatter=label_formatter
    )

    bar = (
        Bar(init_opts=opts.InitOpts(width="1250px", height="550px"))
        .add_xaxis(df[x_axis_col].astype(str).tolist())
        .add_yaxis("看涨存量", df[call_col].tolist(), bar_width=10, itemstyle_opts=opts.ItemStyleOpts(color="#377DD8"), label_opts=label_style_opts)
        .add_yaxis("看跌存量", df[put_col].tolist(), bar_width=10, itemstyle_opts=opts.ItemStyleOpts(color="#F44336"), label_opts=label_style_opts)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="期权存量值对比"),
            xaxis_opts=opts.AxisOpts(name="金价", axislabel_opts=opts.LabelOpts(rotate=45, font_size=8), interval=12),
            yaxis_opts=opts.AxisOpts(name="存量值"),
            datazoom_opts=[opts.DataZoomOpts(type_="slider"), opts.DataZoomOpts(type_="inside")],
            tooltip_opts=opts.TooltipOpts(trigger="axis", axis_pointer_type="cross"),
            toolbox_opts=opts.ToolboxOpts(is_show=True, feature={
                "dataZoom": {"show": True, "title": {"zoom": "区域缩放", "back": "缩放重置"}, "yAxisIndex": "none"},
                "saveAsImage": opts.ToolBoxFeatureSaveAsImageOpts(title="保存图片"),
                "restore": opts.ToolBoxFeatureRestoreOpts(title="重置"),
                "magicType": {"show": True, "type": ["line", "bar"], "title": {"line": "切换为折线图", "bar": "切换为柱状图"}},
                "myTool": { "title": "切换数值标签", "icon": "path://M6.7,22.9h10V25h-10z M6.7,17.4h16.7v2.1H6.7z M6.7,11.9h16.7v2.1H6.7z", "onclick": js_code_toggle_label },
            })
        )
    )
    return bar

# ==============================================================================
# 4. HTML 后处理与交互注入模块 (HTML Post-processing & Interaction)
# ==============================================================================
def add_interactive_features_to_html(html_file_path: str, original_xaxis_data: pd.Series):
    """向生成的HTML文件注入交互控件和对应的JavaScript脚本，实现高级联动功能。"""
    js_original_xaxis_data = original_xaxis_data.tolist()
    
    # 定义要插入的HTML控件
    html_controls = """
<div style="text-align: center; padding: 15px; font-family: Arial, sans-serif; border-bottom: 1px solid #ccc; margin-bottom: 15px; background-color: #f9f9f9;">
    <label for="diffInput">调整差价 : </label>
    <input type="number" id="diffInput" placeholder="" step="1" 
           style="padding: 5px; border-radius: 4px; border: 1px solid #ccc; width: 100px;">
    <button onclick="updateChartsXAxis()" 
            style="padding: 5px 10px; margin-left: 10px; cursor: pointer; background-color: #377DD8; color: white; border: none; border-radius: 4px;">
        更新图表
    </button>
    <button onclick="resetChartsXAxis()"
            style="padding: 5px 10px; margin-left: 5px; cursor: pointer; background-color: #757575; color: white; border: none; border-radius: 4px;">
        重置
    </button>
</div>
"""
    # 定义要注入的JS脚本，包含缩放联动和X轴更新逻辑
    js_script = f"""
<script type="text/javascript">
    // 保存从Python传入的原始X轴数据
    const originalXAxisData = {js_original_xaxis_data};

    // 辅助函数：使用Pyecharts最可靠的方式获取所有图表实例
    function getAllChartInstances() {{
        const instances = [];
        document.querySelectorAll('.chart-container').forEach(dom => {{
            const instance = window['chart_' + dom.id];
            if (instance) {{ instances.push(instance); }}
        }});
        return instances;
    }}

    // 函数：根据输入框的值更新所有图表的X轴
    function updateChartsXAxis() {{
        const charts = getAllChartInstances();
        if (charts.length === 0) return;
        const diffValue = parseFloat(document.getElementById('diffInput').value) || 0;
        const newXAxisData = originalXAxisData.map(price => (price - diffValue).toString());
        charts.forEach(chart => chart.setOption({{ xAxis: [{{ data: newXAxisData }}] }}));
    }}

    // 函数：重置所有图表的X轴为原始数据
    function resetChartsXAxis() {{
        const charts = getAllChartInstances();
        if (charts.length === 0) return;
        document.getElementById('diffInput').value = '';
        const originalXAxisStrings = originalXAxisData.map(price => price.toString());
        charts.forEach(chart => chart.setOption({{ xAxis: [{{ data: originalXAxisStrings }}] }}));
    }}

    // 页面加载完成后，设置图表间的缩放联动
    window.onload = function() {{
        // 使用setTimeout确保图表已完全初始化
        setTimeout(function() {{
            const charts = getAllChartInstances();
            if (charts.length > 1) {{
                // 状态锁：防止 'datazoom' 事件的无限反馈循环
                let isUpdatingByCode = false;

                const chart1 = charts[0];
                const chart2 = charts[1];

                // 为图表1设置监听器，当其缩放时，同步到图表2
                chart1.on('datazoom', function (params) {{
                    if (isUpdatingByCode) {{ return; }}
                    isUpdatingByCode = true;
                    chart2.dispatchAction({{ type: 'dataZoom', start: params.start, end: params.end }});
                    isUpdatingByCode = false;
                }});

                // 为图表2设置监听器，当其缩放时，同步到图表1
                chart2.on('datazoom', function (params) {{
                    if (isUpdatingByCode) {{ return; }}
                    isUpdatingByCode = true;
                    chart1.dispatchAction({{ type: 'dataZoom', start: params.start, end: params.end }});
                    isUpdatingByCode = false;
                }});
                
                console.log('图表缩放联动已成功设置！');
            }}
        }}, 500);
    }};
</script>
"""
    try:
        with open(html_file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
            
        # 在 <body> 标签后插入HTML控件
        body_start_index = html_content.lower().find('<body')
        if body_start_index != -1:
            body_tag_end_index = html_content.find('>', body_start_index)
            if body_tag_end_index != -1:
                insert_pos = body_tag_end_index + 1
                html_content = html_content[:insert_pos] + html_controls + html_content[insert_pos:]
                
        # 在 </body> 标签前插入JavaScript脚本
        html_content = html_content.replace('</body>', js_script + '\\n</body>', 1)
        
        with open(html_file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        print(f"交互功能已成功注入到 '{html_file_path}'")
    except Exception as e:
        print(f"向HTML文件注入交互功能时出错: {e}")

# ==============================================================================
# 5. 程序执行入口 (Execution Entry Point)
# ==============================================================================
if __name__ == "__main__":
    main()