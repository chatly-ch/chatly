import configparser
import os
import sys


class configer:
    # 默认使用开发环境
    __configFIle = 'conf/configDev.ini'
    __confger = None

    def __init__(self, relative_path=''):
        if len(sys.argv) > 1:
            for x in sys.argv[1:]:
                if x == "--prod":
                    self.__configFIle = 'conf/configProd.ini'
                    break

        self.__confger = configparser.ConfigParser()
        self.__confger.optionxform = lambda option: option
        self.__confger.read(relative_path + self.__configFIle, encoding="utf-8")

    def getConfiger(self):
        return self.__confger

    def getOption(self, section):
        return self.__confger.options(section)

    def getValueByKey(self, section, option):
        return self.__confger.get(section, option)

    def getJsonByOption(self, section):
        config_item_list = self.getOption(section)
        result = {}
        for option in config_item_list:
            result[option] = self.getValueByKey(section, option)
        return result


current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
relative_path = f"{current_dir}/"
conf = configer(relative_path)

"""
全局配置参数
"""

SERPER_API_KEY = conf.getValueByKey("google_search", "SERPER_API_KEY")

TAVILY_API_KEY = conf.getValueByKey("search_api_key", "tavily")

FILE_URL = conf.getValueByKey("file", "FILE_URL")

LLM_CONFIG = conf.getJsonByOption("llm_config")

AGENT_CONFIG = conf.getJsonByOption("agent_config")

MEMORY_CONFIG = conf.getJsonByOption("memory_config")

SHOW_INTERMEDIATE_STEPS = conf.getValueByKey("display", "SHOW_INTERMEDIATE_STEPS")

MYSQL_CONFIG = conf.getJsonByOption("mysql_config")

# 高德地图MCP配置
AMAP_CONFIG = conf.getJsonByOption("mcpServers.amap-amap-sse")

MILVUS_CONFIG = conf.getJsonByOption("milvus_config")

# SERPER_API_KEY ='bb4e87063a7c59b6d2791fb2f50e5388cddbaed5'
#
# FILE_URL = "http://172.16.50.116:8000"
#
# # Agent 配置
# LLM_CONFIG = {
#     # "base_url": "http://140.207.205.59:18082/v1",
#     "base_url": "http://140.207.205.59:18086/v1",
#     "api_key": "sk-784da07055274a1c9bed4334f51f8508",  # 接口密钥
#     # "api_key": "xiyun-deepseek-v3",  # 接口密钥
#     # "model_name": "DeepSeek-V3", # 模型名称
#     "model_name": "Qwen3-32B-Instruct",  # 模型名称
#     "temperature": 0.0,  # 温度参数
#     "streaming": True  # 开启流式输出
# }
#
# AGENT_CONFIG = {
#     "max_iterations": 10,  # 最大迭代次数
#     "max_execution_time": 120,  # 最大执行时间（秒）
#     "early_stopping_method": "force",  # 早停方法: "force" 或 "generate"
#     "handle_parsing_errors": True,  # 启用解析错误处理
#     "return_intermediate_steps": True,  # 返回中间步骤
#     "verbose": True  # 显示详细信息
# }
#
# # 记忆配置
# MEMORY_CONFIG = {
#     "memory_key": "chat_history",
#     "return_messages": True,
#     "output_key": "output"
# }
#
# # 显示配置
# SHOW_INTERMEDIATE_STEPS = True  # 是否显示中间步骤
#
# # 数据库配置
# MYSQL_CONFIG = {
#     "host": "127.0.0.1",
#     "port": 3306,
#     "user": "root",
#     "password": "123456",
#     "database": "agentdemo",
# }

# # 高德地图MCP配置
# AMAP_CONFIG = {
#     "AMAP_API_KEY": "503ba72e7e42ccc78d04dc9341645ac0",
#     "AMAP_BASE_URL": "https://restapi.amap.com/v3",
# }
