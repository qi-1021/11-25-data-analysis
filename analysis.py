import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import io
from PIL import Image

def analyze_kinetics(df):
    """
    分析动力学数据，返回结果字典
    """
    # 读取数据
    df['反应温度(℃)'] = pd.to_numeric(df['反应温度(℃)'], errors='coerce')

    # 初始浓度
    initial_volumes = {
        'KI': 0.10,
        'Na2S2O3': 0.005,
        '(NH4)2S2O8': 0.10
    }
    total_volume = 25.0

    # 浓度数据
    concentration_data = df.iloc[:5].copy()
    for reagent, conc in initial_volumes.items():
        col = [col for col in concentration_data.columns if reagent in col][0]
        concentration_data[f'{reagent}_conc'] = concentration_data[col] * conc / total_volume

    # 计算速率
    concentration_data['delta_S2O3'] = initial_volumes['Na2S2O3'] * 4.00 / total_volume / 2
    concentration_data['rate'] = concentration_data['delta_S2O3'] / concentration_data['反应时间(s)']
    concentration_data['log_rate'] = np.log10(concentration_data['rate'])
    concentration_data['log_S2O8'] = np.log10(concentration_data['(NH4)2S2O8_conc'])
    concentration_data['log_I'] = np.log10(concentration_data['KI_conc'])

    # 计算m
    m_data = concentration_data.iloc[:3]
    m, _, r_m, _, _ = stats.linregress(m_data['log_S2O8'], m_data['log_rate'])

    # 计算n
    n_data = concentration_data.iloc[3:5]
    n, _, r_n, _, _ = stats.linregress(n_data['log_I'], n_data['log_rate'])

    # 温度数据
    temperature_data = df.iloc[5:9].copy()
    temperature_data['T'] = temperature_data['反应温度(℃)'] + 273.15
    temperature_data['1/T'] = 1 / temperature_data['T']

    for reagent, conc in initial_volumes.items():
        col = [col for col in temperature_data.columns if reagent in col][0]
        temperature_data[f'{reagent}_conc'] = temperature_data[col] * conc / total_volume

    temperature_data['delta_S2O3'] = initial_volumes['Na2S2O3'] * 4.00 / total_volume / 2
    temperature_data['rate'] = temperature_data['delta_S2O3'] / temperature_data['反应时间(s)']

    temperature_data['k'] = temperature_data['rate'] / (temperature_data['(NH4)2S2O8_conc']**m * temperature_data['KI_conc']**n)
    temperature_data['log_k'] = np.log10(temperature_data['k'])

    # 活化能
    slope, _, r_value, _, _ = stats.linregress(temperature_data['1/T'], temperature_data['log_k'])
    Ea = -slope * 2.303 * 8.314 / 1000

    # 生成图像
    plt.figure(figsize=(8, 6))
    plt.plot(temperature_data['1/T'], temperature_data['log_k'], 'o-', color='blue')
    plt.xlabel('1/T (K⁻¹)')
    plt.ylabel('lg k')
    plt.title('lg k vs 1/T')
    plt.grid(True)

    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, bbox_inches='tight')
    buf.seek(0)
    img = Image.open(buf)
    plt.close()

    # 结果
    results = {
        'm': round(m, 2),
        'n': round(n, 2),
        'r_m': round(r_m**2, 3),
        'r_n': round(r_n**2, 3),
        'Ea': round(Ea, 2),
        'r_Ea': round(r_value**2, 3),
        'temperatures': temperature_data['反应温度(℃)'].tolist(),
        'k_values': [f"{k:.2e}" for k in temperature_data['k']],
        'img': img
    }

    return results