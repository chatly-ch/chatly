from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import Dict, Any, List
import tempfile
import os
import logging
from uuid import uuid4

from app.common.config import MILVUS_CONFIG
from app.tools.milvus_store import MilvusStore
from app.controller.knowledge_base.document_parser import parse_file
from app.controller.schemas import Chunk  # 导入 schemas 中的 Chunk 类

router = APIRouter(prefix="/knowledge-base", tags=["知识库"])
logger = logging.getLogger(__name__)

'''milvus_store = MilvusStore(
    vector_store_config=MILVUS_CONFIG,
    name=MILVUS_CONFIG.get("collection_name", "knowledge_base"),
)'''


@router.post("/add-document", response_model=Dict[str, Any])
async def add_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="支持的格式：txt、pdf、md"),
    chunk_size: int = File(1000, ge=200, le=5000, description="分块大小（200-5000字符）"),
    chunk_overlap: int = File(100, ge=0, le=500, description="分块重叠度（0-500字符）")
):

    try:
        allowed_extensions = {".txt", ".pdf", ".md", ".markdown"}
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件格式：{file_ext}，支持格式：{allowed_extensions}"
            )
        content = await file.read()
        if len(content) > 50 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="文件大小超过限制（最大50MB）")

        document_dicts = parse_file(
            content=content,
            filename=file.filename,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        if not document_dicts:
            return {
                "status": "warning",
                "message": "文档解析后无有效内容",
                "count": 0,
                "task_id": str(uuid4())  # 生成唯一任务ID
            }

        chunks: List[Chunk] = []
        for i, doc in enumerate(document_dicts):
            chunk = Chunk(
                content=doc["content"],
                metadata={** doc["metadata"], "file_id": str(uuid4())},  # 增加文件唯一标识
                chunk_name=f"{os.path.splitext(file.filename)[0]}-chunk-{i}",
                summary=""
            )
            chunks.append(chunk)

        task_id = str(uuid4())
        if len(chunks) > 100:  # 超过100个分块则异步处理
            background_tasks.add_task(
                process_large_chunks,
                chunks=chunks,
                filename=file.filename,
                task_id=task_id
            )
            return {
                "status": "processing",
                "message": "大文件已进入后台处理队列",
                "task_id": task_id,
                "estimated_chunks": len(chunks)
            }

        #document_ids = milvus_store.load_document(chunks)
        logger.info(f"文档 {file.filename} 处理完成，生成 {len(chunks)} 个分块")

        return {
            "status": "success",
            "message": f"文档 {file.filename} 已成功存入知识库",
            "count": len(chunks),
            #"document_ids": document_ids,
            "task_id": task_id
        }

    except HTTPException:
        raise  # 直接抛出已定义的 HTTP 异常
    except Exception as e:
        logger.error(f"文档处理失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"服务器处理错误: {str(e)}")


def process_large_chunks(chunks: List[Chunk], filename: str, task_id: str):
    """后台处理大文件分块的函数"""
    try:
        #document_ids = milvus_store.load_document(chunks)
        logger.info(f"大文件 {filename} 后台处理完成，task_id: {task_id}")
        # 可在此处添加任务状态更新逻辑（如写入数据库）
    except Exception as e:
        logger.error(f"大文件后台处理失败 task_id: {task_id}, 错误: {str(e)}", exc_info=True)