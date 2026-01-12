from langchain_community.utilities import GoogleSerperAPIWrapper

from langchain_core.tools import Tool

from app.tools.amap_mcp_tool import AMAP_TOOLS
from app.tools.calculator_tool import calculator
from app.tools.db_tool import db_tool_instance
from app.tools.file_generate_tool import save_to_file
from app.tools.milvus_kb_search_tool import search_milvus_text
from app.tools.milvus_store import MilvusStore
from app.tools.milvus_tool import MilvusSearchTool
from app.tools.web_scraper_tool import web_scraper
from app.common.config import SERPER_API_KEY, MILVUS_CONFIG
import logging

logger = logging.getLogger()

search = GoogleSerperAPIWrapper(
    gl='cn',
    hl='zh-cn',
    serper_api_key=SERPER_API_KEY
)


'''milvus_store = MilvusStore(
    vector_store_config=MILVUS_CONFIG,
    name=MILVUS_CONFIG.get("collection_name", "knowledge_base"),
)
milvus_search_tool_instance = MilvusSearchTool(milvus_store=milvus_store)
'''
# 工具列表供 LangChain 使用
TOOLS = [
    calculator,
    Tool(
        name="web_scraper",
        func=web_scraper,
        description="用于从指定URL抓取网页内容并提取文本信息。当需要获取网页上的信息时使用此工具。"
    ),

    Tool(
        name="search_tool",
        func=search.run,
        description="搜索用户所需信息"
    ),
    Tool(
        name="TxtGenerator",
        func=lambda x: save_to_file(x, 'txt'),
        description="txt生成工具，输入到txt文档，输入为文本内容，返回处完成功并附有下载链接"
    ),
    Tool(
        name="MdGenerator",
        func=lambda x: save_to_file(x, 'md'),
        description="markdown生成工具，输入到markdown文档，输入为文本内容，返回处理完成并附有下载链接"
    ),
    Tool(
        name="DataBaseQueryTool",
        func=db_tool_instance.execute_query,
        description="执行MYSQL SELECT查询。输入格式：'SQL查询语句'。示例：'查询users表中数据'"
    ),
    #Tool(
    #    name="MilvusTextSearch",
    #    func=search_milvus_text,
    #   # description="用于在Milvus集合中使用全文搜索查找文本文档。参数为集合名称、查询文本和最大返回结果数。"
    #),

    #Tool(
    #    name="MilvusSimilaritySearch",
    #    func=milvus_search_tool_instance.similarity_search_tool,
    #    description="调用Milvus进行向量相似性搜索，返回与查询文本最相似的结果。参数包括查询文本、返回结果数量(默认3)和可选的元数据过滤条件"
    #),
    *AMAP_TOOLS,
]
