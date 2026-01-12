from typing import Optional, Literal
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    query: str = Field(..., description="用户的查询内容（必填）")
    mode: Literal['react', 'plan'] = Field(
        'react',
        description="处理模式，可选值：'react'（默认）或 'plan'"
    )
    conversation_id: Optional[str] = Field(
        None,
        description="对话ID，为空时自动创建新对话"
    )