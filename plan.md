# 曼哈顿交通系统开发计划 (Development Plan)

本项目旨在开发一个基于 Streamlit 的交通需求预测与可视化系统。
当前状态：**初始化 (Scaffold)** - 仅有 UI 框架和空文件结构。

## 📅 阶段一：数据基础设施 (Data Infrastructure)
> 目标：实现真实数据的加载逻辑，对接曼哈顿 65 个区域的流量数据。

- [x] **1.1 确认数据规格** (已完成：65 区域, 2184 小时步长)
- [ ] **1.2 实现 `src/data_loader.py`**
    - [ ] 实现 `load_geo_data()`：使用 `geopandas` 直接读取 `data/taxi_zones.zip`。
    - [ ] 实现 `load_traffic_data(mode, type)`：加载指定模式（taxi/bike/metro）和类型（pick/drop）的流量。
    - [ ] 实现区域过滤：根据 `manhattan_locations.csv` 过滤地图中的 65 个核心区域。
- [ ] **1.3 数据预处理工具**
    - [ ] 实现数据标准化和形状转换，为后续模型输入做准备。

## 🗺️ 阶段二：可视化引擎 (Visualization Engine)
> 目标：在地图上展示静态和动态的交通热力图/流量图。

- [ ] **2.1 实现 `src/map_utils.py`**
    - [ ] 封装 PyDeck 图层生成逻辑 (如 `create_heatmap_layer`, `create_geojson_layer`)。
    - [ ] 实现基于流量数值的颜色映射工具。
- [ ] **2.2 集成到 UI**
    - [ ] 更新 `app.py`，将空地图替换为基于 `data_loader` 数据的真实渲染。
    - [ ] 添加时间滑块或过滤器，测试地图交互。

## 🧠 阶段三：预测模型核心 (Prediction Core)
> 目标：实现模型加载、推理和评估的流水线。

- [ ] **3.1 实现 `src/model_runner.py`**
    - [ ] 定义统一的模型接口 `TrafficPredictor`。
    - [ ] 实现一个基准模型 (Baseline/Mock)：简单的历史平均或线性回归，确保流程跑通。
    - [ ] (进阶) 实现简单的 LSTM 结构 (基于 PyTorch) 用于演示深度学习能力。
- [ ] **3.2 预测结果可视化**
    - [ ] 在 `app.py` 中用 Plotly/Matplotlib 绘制 "历史 vs 预测" 的折线图。

## 🤖 阶段四：LLM 智能体 (LLM Agent)
> 目标：将数字化的预测结果转化为自然语言建议。

- [ ] **4.1 实现 `src/llm_agent.py`**
    - [ ] 设计 Prompt 模板：输入预测的高峰时段和区域，输出管理建议。
    - [ ] 实现 `generate_suggestion(data)` 函数 (初期可使用规则或模拟返回，后期接入 API)。
- [ ] **4.2 界面展示**
    - [ ] 在 Streamlit 侧边栏或底部展示生成的文本建议。

## 🚀 阶段五：优化与交付 (Optimization)
- [ ] 代码清理与格式化 (Linting)。
- [ ] 编写最终使用文档。
- [ ] 确保依赖完整 (`requirements.txt`)。
