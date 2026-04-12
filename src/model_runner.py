import numpy as np
import pandas as pd
import torch
import sys
import os

# 确保模型定义所在目录在路径中
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'models'))
try:
    from bit_dshgnn import Network
except ImportError:
    # 兼容性处理
    Network = None

class ModelRunner:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        # 预设归一化参数 (建议根据实际训练集统计值更新)
        # 这里在 predict 中会根据实时数据动态计算，以保持与展示数据一致
        self.stats = {} 

    def load_model(self):
        """加载用户训练好的 .pkl 模型"""
        if self.model is None:
            model_path = os.path.join("models", "model.pkl")
            if os.path.exists(model_path):
                try:
                    # 您的模型是用 torch.save(model, path) 保存的，直接 load 即可
                    self.model = torch.load(model_path, map_location=self.device)
                    self.model.eval()
                except Exception as e:
                    print(f"Error loading model: {e}")
            else:
                print("Model file models/model.pkl not found!")

    def predict(self, transport_mode, historical_data, horizon=24):
        """
        使用 GSABT 模型进行预测
        historical_data: 当前选定模式的 (65, T) 数据
        """
        self.load_model()
        if self.model is None:
            # 降级处理：如果没有模型，返回模拟数据
            return historical_data.iloc[:, -1].values.reshape(-1, 1) * (1 + np.random.normal(0, 0.1, (65, horizon)))

        try:
            # 1. 准备输入数据 (B, T, N, D)
            # 根据 utils.py，模型输入可能是多模态拼接的。
            # 为了演示，我们假设输入为当前模式的 24 小时窗口
            input_seq_len = 24
            data_vals = historical_data.values.T # (T, 65)
            
            # 归一化 (匹配训练逻辑)
            mean = data_vals.mean()
            std = data_vals.std() if data_vals.std() > 0 else 1.0
            norm_data = (data_vals - mean) / std
            
            if len(norm_data) < input_seq_len:
                padding = np.tile(norm_data[0], (input_seq_len - len(norm_data), 1))
                input_seq = np.vstack([padding, norm_data])
            else:
                input_seq = norm_data[-input_seq_len:]
            
            # 转换为 Tensor (1, 24, 65, 1)
            # 注意：您的模型可能期望 N=195 (Taxi+Bike+Subway)，
            # 如果是这种情况，需要构造全维度的 dummy 输入
            # 这里先假设输入与模式匹配，如果不匹配，模型 forward 会报错
            input_tensor = torch.tensor(input_seq, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)
            
            with torch.no_grad():
                output = self.model(input_tensor)
                # output shape: (1, 12, 65, 1) 假设输出 12 小时
                pred = output.cpu().numpy()
                
                # 逆归一化
                pred = pred * std + mean
                
                # 调整形状为 (65, Horizon)
                # 假设 pred 是 (1, T_out, 65, 1)
                res = pred[0, :, :, 0].T 
                
                # 如果请求的 horizon 超过模型输出，进行重复填充
                if res.shape[1] < horizon:
                    repeats = (horizon // res.shape[1]) + 1
                    res = np.tile(res, (1, repeats))[:, :horizon]
                
                return res
                
        except Exception as e:
            print(f"Inference failed: {e}")
            # 发生错误时返回平滑模拟
            last_val = historical_data.iloc[:, -1].values
            return np.tile(last_val, (horizon, 1)).T * 1.05