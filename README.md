# 曼哈顿交通需求预测与可视化系统 (Manhattan Traffic Prediction System)

本项目是一个专为研究生毕业论文设计的交通需求预测与可视化系统，主要针对纽约曼哈顿区域。

## 核心功能
- **多模态数据支持**：支持地铁、共享单车和出租车的流量数据展示。
- **区域划分**：基于曼哈顿地理区域进行交通需求分析。
- **预测模型集成**：集成了多种时空预测模型（如 GCN, LSTM 等）。
- **AI 智能建议**：基于预测结果，通过大模型为管理者和乘客提供建议。

## 技术栈
- **Web 框架**: Streamlit (Python)
- **地图可视化**: PyDeck / Leaflet
- **预测引擎**: PyTorch / Scikit-learn
- **数据处理**: Pandas / GeoPandas

## 快速开始
1. 安装依赖：`pip install -r requirements.txt`
2. 运行应用：`streamlit run app.py`
