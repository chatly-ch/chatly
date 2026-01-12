from langchain.agents import create_react_agent
from langchain.memory import ConversationBufferMemory

from app.common.config import MEMORY_CONFIG, AGENT_CONFIG
from app.services.llm_init import llm
from app.services.prompts_react import PROMPT
from app.services.react_output_parser import ReactCustomOutputParser
from app.tools.tools import TOOLS
from langchain.agents import AgentExecutor
import logging

logger = logging.getLogger()


class CustomReActAgentExecutor(AgentExecutor):


    def _call(self, inputs, run_manager=None):
        try:
            return super()._call(inputs, run_manager)
        except Exception as e:
            print(f"Agent 执行过程中发生错误: {e}")
            raise

    def _should_continue(self, iterations: int, time_elapsed: float) -> bool:
        if iterations > self.max_iterations:
            print(f"达到最大迭代次数: {iterations}")
            return False
        if self.max_execution_time and time_elapsed > self.max_execution_time:
            print(f"达到最大执行时间: {time_elapsed:.1f}s")
            return False
        return True


try:
    memory = ConversationBufferMemory(**MEMORY_CONFIG)

    custom_parser = ReactCustomOutputParser()

    agent = create_react_agent(llm, TOOLS, PROMPT, output_parser=custom_parser)

    react_agent_executor = CustomReActAgentExecutor(
        agent=agent,
        tools=TOOLS,
        max_intermediate=10,
        memory=memory,
        **AGENT_CONFIG
    )
    logger.info("Agent组件初始化成功")
except Exception as e:
    logger.error(f"ReAct_Agent组件初始化失败: {str(e)}", exc_info=True)
    raise
