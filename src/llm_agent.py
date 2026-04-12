class TrafficAdvisor:
    def __init__(self):
        self.system_prompt = "你是一位资深的城市交通管理专家，请根据曼哈顿区域的交通预测数据提供管理建议。"

    def generate_suggestions(self, mode, avg_flow, max_flow_zone):
        """
        根据预测摘要生成管理建议
        """
        # 实际开发中，这里会调用 OpenAI 或 Gemini API
        # 目前使用基于逻辑的模板
        
        suggestions = []
        
        if mode == "taxi":
            suggestions.append("🚖 **出租车调度**: 建议向区域 ID {} 增派空载车辆，预计未来一小时需求将达到峰值。".format(max_flow_zone))
            if avg_flow > 50:
                suggestions.append("⚠️ **交通管制**: 当前全岛平均需求较高，建议在百老汇大道等核心地段实施临时交通流量引导。")
        
        elif mode == "bike":
            suggestions.append("🚲 **单车调度**: 建议检查区域 {} 的停车桩容量，避免出现由于还车满额导致的违规停放。".format(max_flow_zone))
            suggestions.append("🌱 **低碳引导**: 鼓励市民通过共享单车完成 '最后一公里'，减轻地铁压力。")
            
        elif mode == "metro":
            suggestions.append("🚇 **地铁运营**: 监测 {} 号线在区域 {} 附近车站的进站流量，必要时增加班次。".format("N/R/W", max_flow_zone))
            suggestions.append("📢 **乘客广播**: 建议在高峰时段通过官方 App 提醒乘客错峰出行。")

        return suggestions

    def get_llm_response(self, prompt):
        """预留接口：接入真实 LLM"""
        return "这是来自 AI 的模拟响应。如需真实建议，请在此处配置 API 调用。"
