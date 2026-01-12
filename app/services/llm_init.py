from langchain_openai import ChatOpenAI
from types import SimpleNamespace
from app.common.config import LLM_CONFIG
import logging

from app.services.custom_chat_model import CustomChatOpenAI

logger = logging.getLogger()

try:
    llm_config = SimpleNamespace(**LLM_CONFIG)

    # 初始化LLM
    llm = CustomChatOpenAI(
        model=llm_config.model_name,
        temperature=llm_config.temperature,
        api_key=llm_config.api_key,
        base_url=llm_config.base_url,
        streaming=llm_config.streaming,
        #max_tokens=llm_config.max_tokens
        extra_body={"enable_thinking": True},
    )
    logger.info(f"LLM初始化成功，模型: {llm_config.model_name}")
except Exception as e:
    logger.error(f"LLM初始化失败: {str(e)}", exc_info=True)
    raise
