from flask import Flask, request, render_template_string
import analysis

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>化学反应动力学数据分析</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .container { max-width: 800px; margin: 0 auto; }
        .upload-form { margin-bottom: 20px; }
        .results { margin-top: 20px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        img { max-width: 100%; height: auto; }
    </style>
</head>
<body>
    <div class="container">
        <h1>化学反应动力学数据分析</h1>
        <p>上传填写好的实验数据模板CSV文件，获取反应级数、速率常数和活化能分析结果。</p>
        
        <form class="upload-form" method="post" enctype="multipart/form-data">
            <input type="file" name="file" accept=".csv" required>
            <button type="submit">上传并分析</button>
        </form>
        
        {% if results %}
        <div class="results">
            <h2>分析结果</h2>
            <h3>反应级数</h3>
            <ul>
                <li>m (S₂O₈²⁻级数): {{ results.m }} (R² = {{ results.r_m }})</li>
                <li>n (I⁻级数): {{ results.n }} (R² = {{ results.r_n }})</li>
            </ul>
            
            <h3>速率常数和活化能</h3>
            <table>
                <tr>
                    <th>温度(℃)</th>
                    <th>速率常数k</th>
                </tr>
                {% for temp, k in zip(results.temperatures, results.k_values) %}
                <tr>
                    <td>{{ temp }}</td>
                    <td>{{ k }}</td>
                </tr>
                {% endfor %}
            </table>
            <p>活化能 Ea: {{ results.Ea }} kJ/mol (R² = {{ results.r_Ea }})</p>
            
            <h3>阿伦尼乌斯图</h3>
            <img src="data:image/png;base64,{{ results.img_base64 }}" alt="lg k vs 1/T">
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    results = None
    if request.method == 'POST':
        file = request.files['file']
        if file and file.filename.endswith('.csv'):
            csv_content = file.read().decode('utf-8')
            try:
                results = analysis.analyze_kinetics(csv_content)
            except Exception as e:
                results = {'error': f'分析出错: {str(e)}'}
        else:
            results = {'error': '请上传有效的CSV文件'}
    return render_template_string(HTML_TEMPLATE, results=results)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)