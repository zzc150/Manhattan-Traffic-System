import streamlit as st
import pandas as pd
import pydeck as pdk

# 设置页面配置
st.set_page_config(page_title="曼哈顿交通需求预测系统", layout="wide")

st.title("🏙️ 曼哈顿交通需求预测与可视化系统")

# 侧边栏配置
st.sidebar.header("控制面板")
transport_mode = st.sidebar.selectbox(
    "选择交通方式",
    ["地铁 (Subway)", "共享单车 (Bike)", "出租车 (Taxi)"]
)

model_type = st.sidebar.selectbox(
    "选择预测模型",
    ["LSTM", "Graph Convolutional Network (GCN)", "Transformer"]
)

st.sidebar.divider()
if st.sidebar.button("开始预测"):
    st.sidebar.success(f"正在使用 {model_type} 预测 {transport_mode}...")

# 主界面布局
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("区域流量地图")
    # 初始默认位置：曼哈顿中心
    initial_view_state = pdk.ViewState(
        latitude=40.7831,
        longitude=-73.9712,
        zoom=11,
        pitch=45,
    )
    
    # 模拟地图层 (后续可替换为真实地理数据)
    st.pydeck_chart(pdk.Deck(
        map_style='mapbox://styles/mapbox/light-v9',
        initial_view_state=initial_view_state,
        layers=[],
    ))

with col2:
    st.subheader("预测结果与建议")
    st.info("请选择交通方式和模型后点击开始预测。")
    
    # AI 建议占位符
    with st.expander("🤖 AI 出行与管理建议"):
        st.write("预测完成后，AI 将根据结果为您生成管理建议...")
