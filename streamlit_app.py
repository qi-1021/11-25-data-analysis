import streamlit as st
import pandas as pd
import analysis

st.title("化学反应动力学数据分析")

st.markdown("上传填写好的实验数据模板CSV文件，获取反应级数、速率常数和活化能分析结果。")

uploaded_file = st.file_uploader("选择CSV文件", type="csv")

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.success("文件上传成功！")
        
        # 分析
        results = analysis.analyze_kinetics(df)
        
        # 显示结果
        st.header("分析结果")
        
        st.subheader("反应级数")
        st.write(f"m (S₂O₈²⁻级数): {results['m']} (R² = {results['r_m']})")
        st.write(f"n (I⁻级数): {results['n']} (R² = {results['r_n']})")
        
        st.subheader("速率常数和活化能")
        table_data = {
            "温度(℃)": results['temperatures'],
            "速率常数k": results['k_values']
        }
        st.table(table_data)
        st.write(f"活化能 Ea: {results['Ea']} kJ/mol (R² = {results['r_Ea']})")
        
        st.subheader("阿伦尼乌斯图")
        st.image(results['img'], caption="lg k vs 1/T")
        
    except Exception as e:
        st.error(f"分析出错: {str(e)}")