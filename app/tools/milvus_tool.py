from typing import List, Dict, Optional

from app.common.config import MILVUS_CONFIG
from app.tools.milvus_store import MilvusStore  # 导入你的MilvusStore类
from langchain.tools import Tool  # 若使用LangChain的Tool
from pydantic import BaseModel, Field  # 用于参数校验


class SimilaritySearchParams(BaseModel):
    query: str = Field(..., description="需要搜索的查询文本")
    top_k: int = Field(3, description="返回的相似结果数量，默认3")
    filter: Optional[Dict] = Field(None, description="元数据过滤条件，如{'source': 'doc1'}")


class MilvusSearchTool:
    def __init__(self, milvus_store: MilvusStore):
        self.milvus_store = milvus_store

    def similarity_search_tool(self, query: str, top_k: int = 3, filter: Optional[Dict] = None) -> List[Dict]:
        """
        调用Milvus进行向量相似性搜索，返回与查询文本最相似的结果

        参数:
            query: 搜索的文本内容
            top_k: 返回的相似结果数量
            filter: 元数据过滤条件（可选）

        返回:
            包含文本、元数据和相似度分数的结果列表
        """
        try:
            results = self.milvus_store.similar_search(
                text=query,
                topk=top_k
            )
            formatted_results = [
                {
                    "text": doc.page_content,
                    "metadata": doc.metadata,
                    "score": doc.score
                } for doc in results
            ]
            return formatted_results
        except Exception as e:
            return {"error": f"搜索失败: {str(e)}"}

if __name__ == '__main__':
    milvus_store = MilvusStore(
        vector_store_config=MILVUS_CONFIG,
        name=MILVUS_CONFIG.get("collection_name", "knowledge_base"),
    )
    milvus_search_tool_instance = MilvusSearchTool(milvus_store=milvus_store)
    milvus_search_tool_instance.similarity_search_tool("登高")