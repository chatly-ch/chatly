from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, add_messages
import operator
from typing import Annotated, List, Tuple, Union

from pydantic import Field
from typing_extensions import TypedDict

from app.services.plan_mode.act_output_parser import Response
from app.services.plan_mode.plan import planner, replanner
from .langgraph_agent_executor import agent_executor




class PlanExecute(TypedDict):
    type: str
    content: List[str]
    input: str
    # callbacks: List[PlanCallbackHandler]
    plan: List[str]
    past_steps: List[Tuple] = Field(default_factory=list)
    response: str
    messages: Annotated[list, add_messages]


async def execute_step(state: PlanExecute, config: RunnableConfig):
    plan = state["plan"]

    plan_str = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(plan))
    task = plan[0]  # 取计划中的第一个任务
    task_formatted = f"""针对以下计划：
{plan_str}\n\n你的任务是执行第1步：{task}"""

    configurable = config.get("configurable", None)

    if not configurable:
        raise ValueError("未找到 configurable 实例")

    msg_queue = configurable.get("msg_queue", None)

    if not msg_queue:
        raise ValueError("未找到 msg_queue 实例")


    conversation_id = configurable.get("thread_id", None)

    if not conversation_id:
        raise ValueError("未找到 conversation_id 实例")

    print(f"step: {task}")
    await msg_queue.put({
        "type": "step",
        "content": task,
        "conversation_id": conversation_id,
    })

    user_msg = ("user", task_formatted)

    messages = [user_msg]
    agent_response = await agent_executor.ainvoke(
        {"messages": messages},
        config=config
    )

    response_content = agent_response["messages"][-1].content

    # ai_msg = ("ai", f"阶段回答：{response_content}")

    return {
        "past_steps": state["past_steps"] + [(task, response_content)]
    }


async def plan_step(state: PlanExecute, config: RunnableConfig):
    user_msg = ("user", state["input"])
    messages = state["messages"] + [user_msg]
    plan = await planner.ainvoke({"messages": messages},
                                 config=config)

    ai_msg = ("ai", f"规划步骤：{plan.steps}")
    return {'plan': plan.steps,
            "messages": [user_msg],
            "past_steps": [],
            "response":""
            }


async def replan_step(state: PlanExecute, config: RunnableConfig):
    output = await replanner.ainvoke(state,config=config)

    if isinstance(output.action, Response):
        ai_msg = ("ai", f"{output.action.response}")
        return {"response": output.action.response,
                "messages": [ai_msg]}
    else:
        return {'plan': output.action.steps}




def should_end(state: PlanExecute):
    if "response" in state and state["response"]:
        return END
    else:
        return "agent"


from langgraph.graph import StateGraph, START

workflow = StateGraph(PlanExecute)

# Add the plan node
workflow.add_node("planner", plan_step)

# Add the execution step
workflow.add_node("agent", execute_step)

# Add a replan node
workflow.add_node("replan", replan_step)

workflow.add_edge(START, "planner")

# From plan we go to agent
workflow.add_edge("planner", "agent")

# From agent, we replan
workflow.add_edge("agent", "replan")

workflow.add_conditional_edges(
    "replan",
    # Next, we pass in the function that will determine which node is called next.
    should_end,
    ["agent", END],
)

checkpointer = MemorySaver()

app = workflow.compile(checkpointer=checkpointer)
