import pandas as pd
import geopandas as gpd
import os

class DataLoader:
    def __init__(self, data_root="data"):
        self.data_root = data_root
        self.manhattan_locs_path = os.path.join(data_root, "manhadun", "manhattan_locations.csv")
        self.map_path = os.path.join(data_root, "taxi_zones.zip")
        self._manhattan_ids = None

    @property
    def manhattan_ids(self):
        """获取曼哈顿 65 个区域的 ID 列表"""
        if self._manhattan_ids is None:
            df = pd.read_csv(self.manhattan_locs_path, header=None)
            self._manhattan_ids = df[0].tolist()
        return self._manhattan_ids

    def load_geo_data(self):
        """直接从 zip 加载地理数据并过滤曼哈顿区域"""
        print(f"Loading map from {self.map_path}...")
        gdf = gpd.read_file(self.map_path)
        
        # 确保 ID 列为整数
        if 'LocationID' not in gdf.columns:
             raise ValueError("Shapefile missing 'LocationID' column")
             
        gdf['LocationID'] = gdf['LocationID'].astype(int)
        
        # 过滤出曼哈顿的 65 个区域
        manhattan_gdf = gdf[gdf['LocationID'].isin(self.manhattan_ids)].copy()
        
        # 转换为 WGS84 坐标系
        manhattan_gdf = manhattan_gdf.to_crs(epsg=4326)
        
        # 关键优化：简化几何图形以防止渲染崩溃
        # tolerance=0.0001 约等于 10米精度，对于全岛视图足够了
        manhattan_gdf['geometry'] = manhattan_gdf.geometry.simplify(0.0001)
        
        return manhattan_gdf

    def load_traffic_data(self, mode="taxi", flow_type="pick", hourly=True):
        """
        加载流量数据
        mode: 'taxi', 'bike', 'metro'
        flow_type: 'pick' (上车/出发), 'drop' (下车/到达)
        """
        import glob
        
        # 映射逻辑：
        # Pick (Start) -> Outflow
        # Drop (End) -> Inflow
        
        file_pattern = ""
        if mode == "taxi":
            if flow_type == "pick": file_pattern = "taxi_outflow.csv"
            else: file_pattern = "taxi_inflow.csv"
        elif mode == "bike":
            if flow_type == "pick": file_pattern = "bike_outflow.csv"
            else: file_pattern = "bike_inflow.csv"
        elif mode == "metro":
            if flow_type == "pick": file_pattern = "subway_outflow.csv"
            else:
                raise ValueError("No drop-off (exit) data available for Metro.")
        
        search_path = os.path.join(self.data_root, "manhadun", file_pattern)
        found_files = glob.glob(search_path)
        
        if not found_files:
            raise FileNotFoundError(f"No data file found matching pattern '{file_pattern}' in {self.data_root}/manhadun")
            
        path = found_files[0]
        # print(f"Loading data from: {path}") # Debug info
            
        # 数据形状预期为 (N_zones, T)
        # 修正：文件包含 Header，且第一列为 ID
        data_df = pd.read_csv(path, header=0, index_col=0)
        
        # 数据清洗：确保索引是整数类型
        data_df.index = data_df.index.astype(int)
        
        # 对齐逻辑：根据 manhattan_ids 筛选和排序
        # 这将自动处理：
        # 1. 过滤掉不在曼哈顿的区域 (如 264 -> 65)
        # 2. 确保行顺序与地图/manhattan_ids 一致
        aligned_data = data_df.loc[self.manhattan_ids]
        
        # 检查是否有 NaN (即 manhattan_ids 有但流量文件里没有的区域)
        if aligned_data.isnull().any().any():
            # print("Warning: Some Manhattan zones match no traffic data. Filling with 0.")
            aligned_data = aligned_data.fillna(0)
            
        return aligned_data

# 测试代码
if __name__ == "__main__":
    loader = DataLoader()
    geo = loader.load_geo_data()
    print(f"Loaded {len(geo)} zones.")
    traffic = loader.load_traffic_data("taxi", "pick")
    print(f"Traffic data shape: {traffic.shape}")
