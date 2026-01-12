'''from types import SimpleNamespace

from langgraph import graph
from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import create_react_agent, ToolNode, tools_condition

from app.common.config import LLM_CONFIG
from app.services.custom_chat_model import CustomChatOpenAI
from app.tools.tools import TOOLS
from langgraph.prebuilt import ToolExecutor


llm_config = SimpleNamespace(**LLM_CONFIG)

# 初始化LLM
llm = CustomChatOpenAI(
    model=llm_config.model_name,
    temperature=llm_config.temperature,
    api_key=llm_config.api_key,
    base_url=llm_config.base_url,
    streaming=llm_config.streaming,
)

agent_workflow_agent_executor = create_react_agent(llm, TOOLS)

tool_node = ToolNode(tools=TOOLS)

tool_executor = ToolExecutor(tools)

async def call_tool(messages):
    actions: list[ToolInvocation] = []
    # Based on the continue condition
    # we know the last message involves a function call
    last_message = messages[-1]
    for tool_call in last_message.additional_kwargs["tool_calls"]:
        function = tool_call["function"]
        function_name = function["name"]
        _tool_input = json.loads(function["arguments"] or "{}")

        # check if we got a null content for tool call
        if messages[-1].content == '':
            messages[-1].content = 'need call function'

        # We construct an ToolInvocation from the function_call
        actions.append(
            ToolInvocation(
                tool=function_name,
                tool_input=_tool_input,
            )
        )
    # We call the tool_executor and get back a response
    responses = await tool_executor.abatch(actions)
    # We use the response to create a ToolMessage
    tool_messages = [
        ToolMessage(
            tool_call_id=tool_call["id"],
            content=response,
            additional_kwargs={"name": tool_call["function"]["name"]},
        )
        for tool_call, response in zip(
            last_message.additional_kwargs["tool_calls"], responses
        )
    ]
    return tool_messages




workflow = StateGraph(MessagesState)

workflow.add_node("agent", agent_workflow_agent_executor)

workflow.add_node("tools", tool_node)

workflow.add_edge(START, "agent")


workflow.add_conditional_edges(
    "agent",
    tools_condition,
)

workflow.add_edge("tools", "agent")

#todo
#checkpointer = MemorySaver()

app = workflow.compile()

# 测试对话
if __name__ == "__main__":
    inputs = {"input": '北京今天的天气怎么样'
             }

    messages = {"messages": [("user", inputs)]}


    config = {"recursion_limit": 50,

              }

    for event in app.stream(messages, config=config):
        for k, v in event.items():
            if k != "__end__":
                print(v)
'''