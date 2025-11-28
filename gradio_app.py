import gradio as gr
import analysis
import pandas as pd

def analyze_csv(file):
    if file is None:
        return "请上传CSV文件", None
    
    try:
        # 读取CSV
        df = pd.read_csv(file.name, encoding='utf-8')
        print(f"读取到数据: {df.shape}")  # 调试信息
        
        # 调用分析函数
        results = analysis.analyze_kinetics(df)
        print("分析完成")  # 调试信息
        
        # 格式化输出
        output = f"""
## 分析结果

### 反应级数
- m (S₂O₈²⁻级数): {results['m']} (R² = {results['r_m']})
- n (I⁻级数): {results['n']} (R² = {results['r_n']})

### 速率常数和活化能
| 温度(℃) | 速率常数k |
|----------|------------|
"""
        for temp, k in zip(results['temperatures'], results['k_values']):
            output += f"| {temp} | {k} |\n"
        
        output += f"\n- **活化能 Ea**: {results['Ea']} kJ/mol (R² = {results['r_Ea']})"
        
        # 返回文本和图像
        return output, results['img']
    
    except Exception as e:
        print(f"错误: {str(e)}")  # 调试信息
        import traceback
        traceback.print_exc()
        return f"分析出错: {str(e)}", None

# 创建Gradio界面
with gr.Blocks(title="化学反应动力学数据分析") as demo:
    gr.Markdown("# 化学反应动力学数据分析")
    gr.Markdown("上传填写好的实验数据模板CSV文件，获取反应级数、速率常数和活化能分析结果。")
    
    with gr.Row():
        file_input = gr.File(label="上传CSV文件", file_types=[".csv"])
        analyze_btn = gr.Button("分析")
    
    with gr.Row():
        text_output = gr.Markdown()
        image_output = gr.Image(label="lg k vs 1/T 图")
    
    analyze_btn.click(analyze_csv, inputs=file_input, outputs=[text_output, image_output])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)