from typing import Dict
from fastapi import APIRouter, Body
from app.controller.chat import chat
from app.controller.schemas import QueryRequest

# 创建一个 APIRouter 实例
router = APIRouter()




@router.get("/conversation_id", response_model=Dict[str, str])
async def new_conversation():
    return await chat.new_conversation()


@router.post("/chat")  # 修改为POST请求
async def stream_chat(request: QueryRequest = Body(..., description="包含用户查询和对话ID的请求体")):
    return await chat.stream_chat(request)


@router.get("/conversation-history/{conversation_id}", response_model=Dict)
async def get_conversation_history(conversation_id: str):
    return await chat.get_conversation_history(conversation_id)
