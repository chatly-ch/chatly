
from app.tools.tools import TOOLS
from .agent_output_parser import CustomAgentOutputParser
from .prompts_plan import PROMPT
from langgraph.prebuilt import create_react_agent

import logging

from ..llm_init import llm

logger = logging.getLogger()



try:


    agent_executor = create_react_agent(llm, TOOLS, prompt=PROMPT)

    logger.info("langgraph-agent初始化成功")
except Exception as e:
    logger.error(f"langgraph-agent初始化失败: {str(e)}", exc_info=True)
    raise
