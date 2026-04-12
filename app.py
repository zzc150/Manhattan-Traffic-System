import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
from dotenv import load_dotenv
from src.data_loader import DataLoader
from src.map_utils import create_plotly_choropleth
from src.model_runner import ModelRunner
from src.llm_agent import TrafficAdvisor

# 加载环境变量
load_dotenv()

# 设置页面配置
st.set_page_config(page_title="曼哈顿交通需求预测系统", layout="wide")

# 初始化组件
@st.cache_resource
def init_components():
    return DataLoader(), ModelRunner(), TrafficAdvisor()

loader, runner, advisor = init_components()

@st.cache_data
def load_base_data():
    gdf = loader.load_geo_data()
    return gdf

# 加载地图数据
try:
    gdf = load_base_data()
except Exception as e:
    st.error(f"无法加载地图数据: {e}")
    st.stop()

st.title("🏙️ 曼哈顿交通需求预测与可视化系统")

# ----------------------
# 侧边栏配置 (Sidebar)
# ----------------------
st.sidebar.header("控制面板")

# 1. 交通方式选择
transport_mode = st.sidebar.selectbox(
    "选择交通方式",
    ["taxi", "bike", "metro"],
    format_func=lambda x: {"taxi": "出租车 (Taxi)", "bike": "共享单车 (Bike)", "metro": "地铁 (Metro)"}[x]
)

# 2. 流量类型选择 (根据模式动态调整)
avail_types = ["pick", "drop"]
if transport_mode == "metro":
    avail_types = ["pick"]
    st.sidebar.info("💡 地铁数据仅包含进站（上车）流量。")

flow_type = st.sidebar.radio(
    "流量类型", 
    avail_types, 
    format_func=lambda x: "上车/出发 (Pick/Out)" if x=="pick" else "下车/到达 (Drop/In)"
)

# 加载流量数据
try:
    traffic_data = loader.load_traffic_data(transport_mode, flow_type)
    
    # 根据 2023-04-01 到 2023-09-30 的信息创建时间索引
    # 2184 小时正好对应这 6 个月的数据 (30+31+30+31+31+30 = 183天 * 24 = 4392小时)
    # 之前诊断显示数据有 4393 列 (含 ID 列后剩余 4392)
    time_index = pd.date_range(start="2023-04-01", periods=traffic_data.shape[1], freq="H")
    
except ValueError as e:
    st.error(f"数据值错误: {e}")
    st.stop()
except FileNotFoundError as e:
    st.error(f"文件缺失: {e}")
    st.stop()

# 4. 时间选择
st.sidebar.subheader("历史查看")
# 使用整数 slider 提高性能
hour_idx = st.sidebar.slider(
    "选择历史时刻索引",
    min_value=0,
    max_value=len(time_index) - 1,
    value=len(time_index) - 1
)
selected_time = time_index[hour_idx]
# 中文格式化显示
st.sidebar.caption(f"📅 当前选定时间: **{selected_time.strftime('%Y年%m月%d日 %H时')}**")

# 5. 模型状态
st.sidebar.subheader("预测设置")
st.sidebar.info("🚀 核心模型: **GSABT (BiT-DSHGNN)**")
st.sidebar.write("该模型在曼哈顿数据集上表现优于所有基线模型。")

st.sidebar.divider()
predict_clicked = st.sidebar.button("开始 AI 智能预测 (未来 24 小时)")

# 固定底图配置
selected_tile_url = "https://wprd01.is.autonavi.com/appmaptile?x={x}&y={y}&z={z}&lang=zh_cn&size=1&scl=1&style=7"

# ----------------------
# 主界面布局 (Main Layout)
# ----------------------
col1, col2 = st.columns([2, 1])

# 预测逻辑
predictions = None
if predict_clicked:
    with st.spinner(f"正在运行 GSABT 深度图学习模型进行推理..."):
        # 执行预测
        predictions = runner.predict(transport_mode, traffic_data)
        st.session_state['predictions'] = predictions
        st.session_state['pred_mode'] = transport_mode
else:
    predictions = st.session_state.get('predictions')

# 左侧：地图可视化
with col1:
    st.subheader(f"区域流量分布 ({transport_mode} - {flow_type})")
    
    # 确定显示的数据
    display_data = traffic_data
    current_idx = hour_idx
    
    # 如果有预测结果且模式匹配，允许展示预测
    if predictions is not None and st.session_state.get('pred_mode') == transport_mode:
        show_pred = st.checkbox("展示预测结果图层", value=True)
        if show_pred:
            display_data = pd.DataFrame(predictions)
            current_idx = 0 # 展示预测的第一小时
    
    # 安全渲染地图
    try:
        # 使用 Plotly 创建地图
        fig_map = create_plotly_choropleth(gdf, display_data, current_idx)
        
        # 使用稳定的 OpenStreetMap 底图
        fig_map.update_layout(
            mapbox_style="open-street-map",
            margin={"r":0,"t":0,"l":0,"b":0}
        )
        
        # 渲染地图并捕获点击
        select_event = st.plotly_chart(fig_map, use_container_width=True, on_select="rerun")
    except Exception as e:
        st.error(f"地图渲染失败: {e}")
        select_event = None

# 右侧：分析与建议
with col2:
    st.subheader("分析与建议")
    
    # 处理地图点击事件 (Plotly)
    selected_zone_id = None
    
    # 检查是否选中了点
    if select_event and select_event.selection and len(select_event.selection["points"]) > 0:
        point = select_event.selection["points"][0]
        if "location" in point:
            selected_zone_id = point["location"]
    
    # 准备绘图数据
    chart_title = ""
    hist_series = None
    pred_series = None
    
    if selected_zone_id:
        st.info(f"📍 当前选中区域 ID: **{selected_zone_id}**")
        try:
            sid = int(selected_zone_id)
            if sid in traffic_data.index:
                # 历史数据切片
                start_idx = max(0, hour_idx - 168)
                end_idx = hour_idx + 1
                hist_series = traffic_data.loc[sid].iloc[start_idx:end_idx]
                chart_title = f"区域 {sid} 流量趋势"
                
                # 预测数据提取
                if predictions is not None:
                    # 找到该区域在 predictions (numpy array) 中的行索引
                    # traffic_data.index 是 LocationID，我们需要它的位置索引
                    row_idx = traffic_data.index.get_loc(sid)
                    pred_series = predictions[row_idx, :]
            else:
                st.warning(f"区域 {sid} 暂无流量数据。")
        except Exception as e:
            st.error(f"提取区域数据失败: {e}")
    
    elif predictions is not None:
        # 未选中区域但有预测，显示全岛平均
        st.success(f"✅ 已生成 GSABT (BiT-DSHGNN) 预测结果")
        st.info("💡 提示：点击地图区域可查看特定区域的预测详情。")
        
        # 历史平均
        start_idx = max(0, hour_idx - 168)
        end_idx = hour_idx + 1
        hist_series = traffic_data.iloc[:, start_idx:end_idx].mean(axis=0)
        chart_title = "全岛平均流量趋势"
        
        # 预测平均
        pred_series = predictions.mean(axis=0)
        
    else:
        st.info("💡 请在左侧地图点击任意区域查看详细历史流量，或点击 '开始预测' 获取全岛趋势。")
        # 默认展示全岛当前时刻历史
        curr_flow = traffic_data.iloc[:, hour_idx]
        st.metric("当前全岛平均流量", f"{curr_flow.mean():.2f}")
        st.metric("当前最高流量区域", f"{gdf.iloc[curr_flow.argmax()]['LocationID']}")

    # 统一绘图逻辑
    if hist_series is not None:
        # 构造绘图 DataFrame
        time_slice = time_index[max(0, hour_idx - 168): hour_idx + 1]
        df_hist = pd.DataFrame({
            'Time': time_slice, 
            'Flow': hist_series.values, 
            'Type': '历史 (History)'
        })
        
        df_list = [df_hist]
        
        if pred_series is not None:
            # 构造预测时间轴 (接在历史最后时刻之后)
            pred_start = time_slice[-1] + pd.Timedelta(hours=1)
            pred_time = pd.date_range(start=pred_start, periods=len(pred_series), freq="H")
            
            df_pred = pd.DataFrame({
                'Time': pred_time, 
                'Flow': pred_series, 
                'Type': '预测 (Prediction)'
            })
            df_list.append(df_pred)
            chart_title += " (含未来 24H 预测)"
        
        df_combined = pd.concat(df_list)
        
        # 使用 Plotly 绘图
        fig = px.line(df_combined, x='Time', y='Flow', color='Type',
                      title=chart_title,
                      color_discrete_map={'历史 (History)': '#1f77b4', '预测 (Prediction)': '#d62728'},
                      markers=True)
        
        # 将预测部分设为虚线
        fig.update_traces(patch={"line": {"dash": "dot"}}, selector={"legendgroup": "预测 (Prediction)"})
        
        st.plotly_chart(fig, use_container_width=True)

        # 如果有预测，且选中了区域，给出 AI 建议
        if pred_series is not None and selected_zone_id:
             # AI 建议
            st.subheader("🤖 AI 区域管理建议")
            # 简单取预测均值传给 advisor
            avg_pred_flow = pred_series.mean()
            suggestions = advisor.generate_suggestions(transport_mode, avg_pred_flow, int(selected_zone_id))
            for s in suggestions:
                st.info(s)