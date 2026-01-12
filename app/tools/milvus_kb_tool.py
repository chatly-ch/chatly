from langchain_core.tools import Tool
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from sentence_transformers import SentenceTransformer
import numpy as np
import logging
from app.common.config import MILVUS_CONFIG
from pymilvus import MilvusClient

logger = logging.getLogger()


class MilvusKB:
    def __init__(self):
        self.embedding_model = SentenceTransformer('BAAI/bge-small-zh-v1.5')
        self._init_milvus()
        self.collection = self._get_or_create_collection()

    def _init_milvus(self):
        try:
            self.host = MILVUS_CONFIG.get("host", "localhost")
            self.port = MILVUS_CONFIG.get("port", "19530")
            # connections.connect("default", host=host, port=port)
            url = f"http://{self.host}:{self.port}"
            self.milvus_client = MilvusClient(
                uri=url, db_name="default"
            )
            logger.info(f"成功连接到Milvus服务器: {self.host}:{self.port}")
        except Exception as e:
            logger.error(f"Milvus连接失败: {str(e)}")
            raise

    def _get_or_create_collection(self):
        collection_name = MILVUS_CONFIG.get("collection_name", "knowledge_base")
        dimension = 384  # bge-small-zh-v1.5的输出维度

        if utility.has_collection(collection_name):
            return Collection(collection_name)

        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dimension),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=4096),
            FieldSchema(name="metadata", dtype=DataType.JSON)
        ]

        schema = CollectionSchema(fields, "本地知识库向量集合")
        collection = Collection(collection_name, schema)

        index_params = {
            "index_type": "IVF_FLAT",
            "metric_type": "L2",
            "params": {"nlist": 128}
        }
        collection.create_index("embedding", index_params)
        logger.info(f"创建新的Milvus集合: {collection_name}")
        return collection

    def add_documents(self, documents, metadata_list=None):
        """添加文档到知识库"""
        if not metadata_list:
            metadata_list = [{} for _ in range(len(documents))]

        embeddings = self.embedding_model.encode(documents)

        data = [
            embeddings.tolist(),
            documents,
            metadata_list
        ]

        self.collection.insert(data)
        self.collection.flush()
        return f"成功添加 {len(documents)} 条文档到知识库"

    def search(self, query, limit=5):
        """检索知识库"""
        query_embedding = self.embedding_model.encode([query])[0]

        self.collection.load()
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=limit,
            output_fields=["text", "metadata"]
        )

        search_results = []
        for hits in results:
            for hit in hits:
                search_results.append({
                    "text": hit.entity.get("text"),
                    "metadata": hit.entity.get("metadata"),
                    "distance": hit.distance
                })

        return search_results


kb_instance = MilvusKB()


def kb_search(query: str, limit: int = 5) -> str:
    """
    检索本地知识库中的相关文档
    :param query: 检索查询词
    :param limit: 返回结果数量，默认5条
    :return: 检索结果
    """
    try:
        results = kb_instance.search(query, limit)
        return str(results)
    except Exception as e:
        return f"知识库检索失败: {str(e)}"


def kb_add(document: str, metadata: str = "{}") -> str:
    """
    向本地知识库添加文档
    :param document: 文档内容
    :param metadata: 文档元数据，JSON格式字符串
    :return: 操作结果
    """
    try:
        import json
        metadata_dict = json.loads(metadata)
        return kb_instance.add_documents([document], [metadata_dict])
    except Exception as e:
        return f"添加文档到知识库失败: {str(e)}"



MILVUS_TOOLS = [
    Tool(
        name="KnowledgeBaseSearch",
        func=kb_search,
        description="用于检索本地知识库中的信息。当需要查询已存储的文档内容时使用此工具。参数为查询词和可选的结果数量。"
    )
]