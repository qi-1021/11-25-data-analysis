import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# 设置matplotlib中文字体
plt.rcParams['font.sans-serif'] = ['Heiti SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 读取实验数据并转换温度列
df = pd.read_csv('实验数据模板.csv', encoding='utf-8')
df['反应温度(℃)'] = pd.to_numeric(df['反应温度(℃)'], errors='coerce')

# 计算浓度影响部分
concentration_data = df.iloc[:5].copy()
initial_volumes = {
    'KI': 0.10, 'Na2S2O3': 0.005, '(NH4)2S2O8': 0.10
}
total_volume = 25.0  # mL

# 计算初始浓度
for reagent, conc in initial_volumes.items():
    col = [col for col in concentration_data.columns if reagent in col][0]
    concentration_data[f'{reagent}_conc'] = concentration_data[col] * conc / total_volume

# 计算反应速率
concentration_data['delta_S2O3'] = 0.005 * 4.00 / total_volume / 2
concentration_data['rate'] = concentration_data['delta_S2O3'] / concentration_data['反应时间(s)']
concentration_data['log_rate'] = np.log10(concentration_data['rate'])
concentration_data['log_S2O8'] = np.log10(concentration_data['(NH4)2S2O8_conc'])
concentration_data['log_I'] = np.log10(concentration_data['KI_conc'])

# 计算反应级数m (使用1-3组，固定[I]，改变[S2O8])
m_data = concentration_data.iloc[:3]
m, intercept_m, r_m, p_m, se_m = stats.linregress(m_data['log_S2O8'], m_data['log_rate'])

# 计算反应级数n (使用4-5组，固定[S2O8]，改变[I])
n_data = concentration_data.iloc[3:5]
n, intercept_n, r_n, p_n, se_n = stats.linregress(n_data['log_I'], n_data['log_rate'])

# 计算温度影响部分 (6-9组)
temperature_data = df.iloc[5:9].copy()
temperature_data['T'] = temperature_data['反应温度(℃)'] + 273.15
temperature_data['1/T'] = 1 / temperature_data['T']

# 计算温度数据的浓度
for reagent, conc in initial_volumes.items():
    col = [col for col in temperature_data.columns if reagent in col][0]
    temperature_data[f'{reagent}_conc'] = temperature_data[col] * conc / total_volume

# 计算速率
temperature_data['delta_S2O3'] = 0.005 * 4.00 / total_volume / 2
temperature_data['rate'] = temperature_data['delta_S2O3'] / temperature_data['反应时间(s)']

# 计算速率常数k
temperature_data['k'] = temperature_data['rate'] / (temperature_data['(NH4)2S2O8_conc']**m * temperature_data['KI_conc']**n)
temperature_data['log_k'] = np.log10(temperature_data['k'])

# 计算活化能
slope, intercept, r_value, p_value, std_err = stats.linregress(temperature_data['1/T'], temperature_data['log_k'])
Ea = -slope * 2.303 * 8.314 / 1000  # kJ/mol

# 生成结果报告
with open('动力学数据分析结果.md', 'w', encoding='utf-8') as f:
    f.write('# 化学反应动力学数据分析结果\n\n')
    f.write('## 实验概述\n')
    f.write('本实验分析了反应速率对浓度的依赖关系和温度的影响，计算反应级数和活化能。\n')
    f.write('反应速率方程：rate = k [S₂O₈²⁻]^m [I⁻]^n\n\n')
    f.write('## 反应级数计算\n')
    f.write('使用1-5组数据计算反应级数，其中1-3组用于确定S₂O₈²⁻的级数m，4-5组用于确定I⁻的级数n。\n')
    f.write('方法：对数线性回归，lg(rate) = m * lg[S₂O₈²⁻] + constant\n\n')
    f.write(f'- **m (S₂O₈²⁻级数)**: {m:.2f} (R² = {r_m**2:.3f})\n')
    f.write(f'- **n (I⁻级数)**: {n:.2f} (R² = {r_n**2:.3f})\n\n')
    f.write('## 速率常数和活化能\n')
    f.write('使用6-9组数据（不同温度）计算速率常数k和活化能Ea。\n')
    f.write('阿伦尼乌斯方程：lg k = -Ea/(2.303RT) + constant\n\n')
    f.write('| 温度(℃) | 速率常数k |\n')
    f.write('|----------|------------|\n')
    for idx, row in temperature_data.iterrows():
        f.write(f'| {row["反应温度(℃)"]} | {row["k"]:.2e} |\n')
    f.write('\n')
    f.write(f'- **活化能 Ea**: {Ea:.2f} kJ/mol (R² = {r_value**2:.3f})\n\n')
    f.write('## 阿伦尼乌斯图\n')
    f.write('生成的lg k vs 1/T图像已保存为 `lgk_vs_1T.png`。\n\n')
    f.write('## 说明\n')
    f.write('- 速率常数k的单位：L^{:.2f} mol^{:.2f} s⁻¹\n'.format(m+n, -(m+n)))
    f.write('- R²值表示线性拟合的优良度，越接近1越好。\n')
    f.write('- 活化能计算基于阿伦尼乌斯方程的斜率。\n')
    
# 绘制lg k - 1/T 图
plt.figure(figsize=(10, 6))
plt.plot(temperature_data['1/T'], temperature_data['log_k'], 'o-', color='blue')
plt.xlabel('1/T (K⁻¹)')
plt.ylabel('lg k')
plt.title('lg k vs 1/T')
plt.grid(True)
plt.savefig('lgk_vs_1T.png', dpi=300)

print("分析完成！")
print("结果文件：动力学数据分析结果.md")
print("图像文件：lgk_vs_1T.png")
print("\n总结：")
print(f"  反应级数: m = {m:.2f}, n = {n:.2f}")
print(f"  活化能: Ea = {Ea:.2f} kJ/mol")
print("请查看生成的.md文件和.png图像以获取详细结果。")