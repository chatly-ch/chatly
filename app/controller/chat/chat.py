import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Dict, AsyncGenerator

from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from app.controller.schemas import QueryRequest
from app.services.open_deep_research.workflow_runner import OpenDeepResearchRunner
from app.services.react_agent_executor import  react_agent_executor
from app.services.react_callback import ReactCallbackHandler
from app.services.plan_mode.workflow_runner import WorkFlowRunner

logger = logging.getLogger()





conversation_store: Dict[str, Dict] = {}


async def new_conversation():
    """创建新对话并返回对话ID"""
    conversation_id = str(uuid.uuid4())
    conversation_store[conversation_id] = {
        "created_at": datetime.now().isoformat(),
        "history": []
    }
    # 存储到Redis，设置过期时间
    '''redis_client.set(
        f"conversation:{conversation_id}",
        json.dumps(conversation_data),
        ex=60 * 60 * 24 * 7
    )'''

    logger.info(f"创建新对话: {conversation_id}")
    return {"conversation_id": conversation_id}


async def stream_chat(
        request: QueryRequest
):
    query = request.query
    conversation_id = request.conversation_id

    if not conversation_id:
        conversation_id = str(uuid.uuid4())
        conversation_store[conversation_id] = {
            "created_at": datetime.now().isoformat(),
            "history": []
        }
        logger.info(f"创建临时对话: {conversation_id}")
    elif conversation_id not in conversation_store:
        logger.error(f"对话ID不存在: {conversation_id}")
        raise HTTPException(status_code=404, detail="对话ID不存在")

    logger.info(f"处理对话 {conversation_id} 的查询: {query}")

    result_queue = asyncio.Queue()
    agent_mode = request.mode

    async def process_agent():
        try:
            callback_handler = ReactCallbackHandler(result_queue, conversation_id)
            await result_queue.put({
                "type": "start",
                "content": "已经接收到您的任务，开始处理...",
                "conversation_id": conversation_id,
            })

            if 'react' == agent_mode:
                result = await react_agent_executor.ainvoke(
                    {"input": query},
                    config={"callbacks": [callback_handler]}
                )
                logger.info(f"ReactAgent执行完成: {conversation_id}")
                final_response = result["output"]

            elif 'plan' == agent_mode:
                workflow = WorkFlowRunner(query, result_queue, conversation_id)
                final_response = await workflow.run()
                logger.info(f"workflow执行完成: {conversation_id}")
            elif 'open_deep_research' == agent_mode:
                query_type = request.type
                deep_research = OpenDeepResearchRunner(query,query_type, result_queue, conversation_id)
                final_response = await deep_research.run()
                logger.info(f"OpenDeepResearchRunner执行完成: {conversation_id}")

            logger.info(f"对话历史 {conversation_store[conversation_id]}")

            conversation_store[conversation_id]["history"].append({
                "query": query,
                "answer": final_response,
                "timestamp": datetime.now().isoformat(),
            })


        except Exception as e:
            error_msg = f"处理查询时出错: {str(e)}"
            logger.error(f"对话 {conversation_id} 处理错误: {error_msg}", exc_info=True)
            await result_queue.put({
                "type": "error",
                "content": error_msg,
                "conversation_id": conversation_id,
                "step": -1
            })

        finally:
            await result_queue.put(None)

    asyncio.create_task(process_agent())

    async def event_generator() -> AsyncGenerator[str, None]:
        while True:
            data = await result_queue.get()
            if data is None:
                break
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


async def get_conversation_history(conversation_id: str):
    if conversation_id not in conversation_store:
        raise HTTPException(status_code=404, detail="对话ID不存在")
    return conversation_store[conversation_id]


