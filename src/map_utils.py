import plotly.express as px
import pandas as pd

def create_plotly_choropleth(gdf, traffic_series, hour_idx):
    """
    使用 Plotly 创建区域着色图 (适配点击交互)
    """
    # 准备地图数据
    plot_gdf = gdf.copy()
    plot_gdf['flow'] = traffic_series.iloc[:, hour_idx].values
    
    # 强制将 LocationID 转为字符串，这是 Plotly 匹配的最佳实践
    plot_gdf['LocationID_str'] = plot_gdf['LocationID'].astype(str)
    
    # 构造 GeoJSON 字典
    # Plotly 需要一个带有 'id' 字段的 feature 集合
    # 注意：这里是一个潜在的性能瓶颈点，如果 geometry 复杂
    geojson = plot_gdf.__geo_interface__
    for i, feature in enumerate(geojson['features']):
        feature['id'] = str(plot_gdf.iloc[i]['LocationID'])

    # 使用 Plotly Express
    fig = px.choropleth_mapbox(
        plot_gdf,
        geojson=geojson,
        locations="LocationID_str", # 匹配 feature.id
        color="flow",
        color_continuous_scale="Reds",
        range_color=(0, plot_gdf['flow'].max() if plot_gdf['flow'].max() > 0 else 100),
        center={"lat": 40.7831, "lon": -73.9712},
        zoom=10,
        opacity=0.6,
        labels={'flow': '流量'},
        hover_data={"LocationID": True, "flow": True}
    )
    
    # 设置布局
    fig.update_layout(
        margin={"r":0,"t":0,"l":0,"b":0},
        mapbox_style="white-bg", # 使用自定义底图
    )
    
    return fig