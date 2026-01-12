from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver

from langgraph.constants import Send
from langgraph.graph import START, END, StateGraph
from langgraph.types import interrupt, Command

from app.services.llm_init import llm
from .llm_output_parser import QueriesOutputParser, SectionsOutputParser, SectionContentOutputParser
from .state import (
    ReportStateInput,
    ReportStateOutput,
    Sections,
    ReportState,
    SectionState,
    SectionOutputState,
    Queries,
    Feedback
)

from .prompts import (
    report_planner_query_writer_instructions,
    report_planner_instructions,
    query_writer_instructions,
    section_writer_instructions,
    final_section_writer_instructions,
    section_grader_instructions,
    section_writer_inputs
)

from .configuration import Configuration

from .utils import (
    format_sections,
    get_config_value,
    get_search_params,
    select_and_execute_search,
    get_today_str
)


## Nodes --

async def generate_report_plan(state: ReportState, config: RunnableConfig):
    """Generate the initial report plan with sections.

    This node:
    1. Gets configuration for the report structure and search parameters
    2. Generates search queries to gather context for planning
    3. Performs web searches using those queries
    4. Uses an LLM to generate a structured plan with sections

    Args:
        state: Current graph state containing the report topic
        config: Configuration for models, search APIs, etc.

    Returns:
        Dict containing the generated sections
    """

    # Inputs
    topic = state["topic"]

    # Get list of feedback on the report plan
    feedback_list = state.get("feedback_on_report_plan", [])

    # Concatenate feedback on the report plan into a single string
    feedback = " /// ".join(feedback_list) if feedback_list else ""

    # Get configuration
    configurable = Configuration.from_runnable_config(config)
    report_structure = configurable.report_structure
    number_of_queries = configurable.number_of_queries
    search_api = get_config_value(configurable.search_api)
    search_api_config = configurable.search_api_config or {}  # Get the config dict, default to empty
    params_to_pass = get_search_params(search_api, search_api_config)  # Filter parameters

    # Convert JSON object to string if necessary
    if isinstance(report_structure, dict):
        report_structure = str(report_structure)

    # Format system instructions
    system_instructions_query = report_planner_query_writer_instructions.format(
        topic=topic,
        report_organization=report_structure,
        number_of_queries=number_of_queries,
        today=get_today_str()
    )

    queries_parser = QueriesOutputParser()
    queries_llm = llm | queries_parser

    query_message = """
# 任务目标
生成有助于规划报告章节的搜索查询列表，用于支撑报告各章节的内容调研与素材收集。
# 输出要求（必须严格遵守）
1. 回复仅包含 ```json 开头、``` 结尾的Markdown JSON代码块，无任何额外文字、注释、说明或换行；
2. JSON结构必须包含一个顶层字段：queries（类型为数组），queries数组中的每个元素为一个搜索查询对象，且必须包含唯一字段：search_query（类型为字符串）
# 大模型输出示例（符合要求）
```json
{
  "queries": [
    {
      "search_query": "2025人工智能行业报告 通用章节框架 行业标杆案例"
    },
    {
      "search_query": "AI大模型章节 核心指标 调研方法 数据来源"
    },
    {
      "search_query": "2025AI行业报告 结论与展望章节 撰写思路 参考模板"
    }
  ]
}
"""

    # Generate queries
    results = await queries_llm.ainvoke([SystemMessage(content=system_instructions_query),
                                         HumanMessage(
                                             content=query_message)], config=config)

    # Web search
    query_list = [query.search_query for query in results.queries]

    # Search the web with parameters
    source_str = await select_and_execute_search(search_api, query_list, params_to_pass)

    # Format system instructions
    system_instructions_sections = report_planner_instructions.format(topic=topic, report_organization=report_structure,
                                                                      context=source_str, feedback=feedback)

    # Report planner instructions
    planner_message = """生成报告的各个章节。你的回复必须包含一个 “sections” 字段，该字段为章节列表。每个章节需包含：名称（name）、描述（description）、研究内容（research）和正文（content）四个字段，生成的Json内容用 ```json markdown代码块格式"""

    # Generate the report sections
    sections_parser = SectionsOutputParser()
    sections_llm = llm | sections_parser
    # structured_llm = llm.with_structured_output(Sections)
    report_sections = await sections_llm.ainvoke([SystemMessage(content=system_instructions_sections),
                                                  HumanMessage(content=planner_message)], config=config)

    # Get sections
    sections = report_sections.sections

    configurable = config.get("configurable", None)
    msg_queue = configurable.get("msg_queue", None)
    conversation_id = configurable.get("thread_id", None)

    await msg_queue.put({
        "type": "section",
        "content": "\n".join([f"{section.name}：{section.description}" for section in sections]),
        "conversation_id": conversation_id
    })

    return {"sections": sections}


async def human_feedback(state: ReportState, config: RunnableConfig) -> Command[
    Literal["generate_report_plan", "build_section_with_web_research"]]:
    # Get sections
    sections = state['sections']
    sections_str = "\n".join([f"{section.name}：{section.description}" for section in sections])

    # Get feedback on the report plan from interrupt
    interrupt_message = f"""请对以下报告计划提供反馈。\n\n{sections_str}\n\n该报告计划是否符合你的需求？\n若认可该报告计划，请回复 “确认”。\n或提供反馈意见，以便重新生成报告计划："""

    feedback = interrupt(interrupt_message)
    research_sections = [s for s in sections if s.research]
    feedback_on_report_plan = []
    if isinstance(feedback, str):
        feedback_on_report_plan = [feedback]

    return {"current_research_section_idx": 0,
            "research_sections": research_sections,
            "feedback": feedback,
            "feedback_on_report_plan": feedback_on_report_plan}


async def generate_queries(state: SectionState, config: RunnableConfig):
    """Generate search queries for researching a specific section.

    This node uses an LLM to generate targeted search queries based on the
    section topic and description.

    Args:
        state: Current state containing section details
        config: Configuration including number of queries to generate

    Returns:
        Dict containing the generated search queries
    """

    # Get state
    topic = state["topic"]
    section = state["section"]

    # Get configuration
    configurable = Configuration.from_runnable_config(config)
    number_of_queries = configurable.number_of_queries

    system_instructions = query_writer_instructions.format(topic=topic,
                                                           section_topic=section.description,
                                                           number_of_queries=number_of_queries,
                                                           today=get_today_str())

    queries_parser = QueriesOutputParser()
    queries_llm = llm | queries_parser

    query_message = """
# 任务目标
生成有助于规划报告章节的搜索查询列表，用于支撑报告各章节的内容调研与素材收集。
# 输出要求（必须严格遵守）
1. 回复仅包含 ```json 开头、``` 结尾的Markdown JSON代码块，无任何额外文字、注释、说明或换行；
2. JSON结构必须包含一个顶层字段：queries（类型为数组），queries数组中的每个元素为一个搜索查询对象，且必须包含唯一字段：search_query（类型为字符串）
# 大模型输出示例（符合要求）
```json
{
  "queries": [
    {
      "search_query": "2025人工智能行业报告 通用章节框架 行业标杆案例"
    },
    {
      "search_query": "AI大模型章节 核心指标 调研方法 数据来源"
    },
    {
      "search_query": "2025AI行业报告 结论与展望章节 撰写思路 参考模板"
    }
  ]
}"""

    # Generate queries
    queries = await queries_llm.ainvoke([SystemMessage(content=system_instructions),
                                         HumanMessage(
                                             content=query_message)], config={"callbacks": []})

    return {"search_queries": queries.queries}


async def search_web(state: SectionState, config: RunnableConfig):
    """Execute web searches for the section queries.

    This node:
    1. Takes the generated queries
    2. Executes searches using configured search API
    3. Formats results into usable context

    Args:
        state: Current state with search queries
        config: Search API configuration

    Returns:
        Dict with search results and updated iteration count
    """

    # Get state
    search_queries = state["search_queries"]

    # Get configuration
    configurable = Configuration.from_runnable_config(config)
    search_api = get_config_value(configurable.search_api)
    search_api_config = configurable.search_api_config or {}  # Get the config dict, default to empty
    params_to_pass = get_search_params(search_api, search_api_config)  # Filter parameters

    # Web search
    query_list = [query.search_query for query in search_queries]

    # Search the web with parameters
    source_str = await select_and_execute_search(search_api, query_list, params_to_pass)

    return {"source_str": source_str, "search_iterations": state["search_iterations"] + 1}


async def write_section(state: SectionState, config: RunnableConfig) -> Command[Literal[END, "search_web"]]:
    topic = state["topic"]
    section = state["section"]
    source_str = state["source_str"]

    configurable = Configuration.from_runnable_config(config)

    section_writer_inputs_formatted = section_writer_inputs.format(topic=topic,
                                                                   section_name=section.name,
                                                                   section_topic=section.description,
                                                                   context=source_str,
                                                                   section_content=section.content)

    content_parser = SectionContentOutputParser()
    section_content_llm = llm | content_parser
    section_content = await section_content_llm.ainvoke([SystemMessage(content=section_writer_instructions),
                                                         HumanMessage(content=section_writer_inputs_formatted)],
                                                        config)

    ori_config = config.get("configurable", None)
    msg_queue = ori_config.get("msg_queue", None)
    conversation_id = ori_config.get("thread_id", None)

    await msg_queue.put({
        "type": "section_content",
        "content": section_content.section_content,
        "conversation_id": conversation_id
    })

    # Write content to the section object
    section.content = section_content.section_content

    # Grade prompt
    section_grader_message = ("为报告评分，并考虑针对缺失信息的后续问题。 "
                              "若评分为 “pass”，则所有后续查询均返回空字符串。 "
                              "评分为 “fail”，则提供具体的搜索查询以收集缺失的信息。")

    section_grader_instructions_formatted = section_grader_instructions.format(topic=topic,
                                                                               section_topic=section.description,
                                                                               section=section.content,
                                                                               number_of_follow_up_queries=configurable.number_of_queries)

    reflection_model = llm.with_structured_output(Feedback)
    # Generate feedback
    feedback = await reflection_model.ainvoke([SystemMessage(content=section_grader_instructions_formatted),
                                               HumanMessage(content=section_grader_message)],
                                              config={"callbacks": []})

    # If the section is passing or the max search depth is reached, publish the section to completed sections
    if feedback.grade == "pass" or state["search_iterations"] >= configurable.max_search_depth:
        # Publish the section to completed sections
        update = {"completed_sections": [section]}
        if configurable.include_source_str:
            update["source_str"] = source_str
        return Command(update=update, goto="trigger_next_research_section")

    # Update the existing section with new content and update search queries
    else:
        return Command(
            update={"search_queries": feedback.follow_up_queries, "section": section},
            goto="search_web"
        )


async def write_final_sections(state: SectionState, config: RunnableConfig):
    configurable = Configuration.from_runnable_config(config)

    topic = state["topic"]
    section = state["section"]
    completed_report_sections = state["report_sections_from_research"]
    system_instructions = final_section_writer_instructions.format(topic=topic, section_name=section.name,
                                                                   section_topic=section.description,
                                                                   context=completed_report_sections)

    content_parser = SectionContentOutputParser()
    section_content_llm = llm | content_parser
    query_message = """根据提供的来源生成一个报告内容。你的回复必须包含且仅包含 “section_content” 一个字段，该字段为生成的内容。生成的Json内容用 ```json markdown代码块格式"""
    section_content = await section_content_llm.ainvoke([SystemMessage(content=system_instructions),
                                                         HumanMessage(content=query_message)])
    configurable = config.get("configurable", None)
    msg_queue = configurable.get("msg_queue", None)
    conversation_id = configurable.get("thread_id", None)

    await msg_queue.put({
        "type": "section_content",
        "content": section_content.section_content,
        "conversation_id": conversation_id
    })

    section.content = section_content.section_content

    return {"completed_sections": [section]}


def gather_completed_sections(state: ReportState):
    completed_sections = state["completed_sections"]

    completed_report_sections = format_sections(completed_sections)

    not_research_sections = [s for s in state["sections"] if not s.research]

    return {"report_sections_from_research": completed_report_sections,
            "current_final_section_idx": 0,
            "not_research_sections": not_research_sections}


def compile_final_report(state: ReportState, config: RunnableConfig):
    # Get configuration
    configurable = Configuration.from_runnable_config(config)

    # Get sections
    sections = state["sections"]
    completed_sections = {s.name: s.content for s in state["completed_sections"]}

    # Update sections with completed content while maintaining original order
    for section in sections:
        section.content = completed_sections[section.name]

    # Compile final report
    all_sections = "\n\n".join([s.content for s in sections])

    if configurable.include_source_str:
        return {"final_report": all_sections, "source_str": state["source_str"]}
    else:
        return {"final_report": all_sections}


def initiate_final_section_writing(state: ReportState):
    return [
        Send("write_final_sections", {"topic": state["topic"], "section": s,
                                      "report_sections_from_research": state["report_sections_from_research"]})
        for s in state["sections"]
        if not s.research
    ]


async def trigger_next_final_section(state: ReportState) -> Command:
    not_research_sections = state["not_research_sections"]

    total = len(not_research_sections)
    current_idx = state["current_final_section_idx"]

    if current_idx >= total:
        current_section = ""
    else:
        current_section = not_research_sections[current_idx]

    return {"section": current_section,
            "current_final_section_idx": current_idx + 1}


async def trigger_next_research_section(state: ReportState) -> Command:
    research_sections = state["research_sections"]

    total = len(research_sections)
    current_idx = state["current_research_section_idx"]

    if current_idx >= total:
        current_section = ""
    else:
        current_section = research_sections[current_idx]

    return {"section": current_section,
            "current_research_section_idx": current_idx + 1,
            "topic": state["topic"],
            "search_iterations": 0,
            "research_sections": research_sections}


# Add nodes
section_builder = StateGraph(SectionState, output=SectionOutputState)
section_builder.add_node("generate_queries", generate_queries)
section_builder.add_node("search_web", search_web)
section_builder.add_node("write_section", write_section)

# Add edges
section_builder.add_edge(START, "generate_queries")
section_builder.add_edge("generate_queries", "search_web")
section_builder.add_edge("search_web", "write_section")

# Outer graph for initial report plan compiling results from each section --

# Add nodes
builder = StateGraph(ReportState, input=ReportStateInput, output=ReportStateOutput, config_schema=Configuration)
builder.add_node("generate_report_plan", generate_report_plan)
builder.add_node("human_feedback", human_feedback)
builder.add_node("build_section_with_web_research", section_builder.compile())
builder.add_node("gather_completed_sections", gather_completed_sections)
builder.add_node("write_final_sections", write_final_sections)
builder.add_node("compile_final_report", compile_final_report)
builder.add_node("trigger_next_final_section", trigger_next_final_section)
builder.add_node("trigger_next_research_section", trigger_next_research_section)

# Add edges
builder.add_edge(START, "generate_report_plan")
builder.add_edge("generate_report_plan", "human_feedback")

builder.add_conditional_edges(
    "human_feedback",
    lambda state: "trigger_next_research_section"
    if isinstance(state["feedback"], bool) and state["feedback"] is True
    else "generate_report_plan",
    ["trigger_next_research_section", "generate_report_plan"]
)

builder.add_conditional_edges(
    "trigger_next_research_section",
    lambda state:
    "build_section_with_web_research"
    if state["current_research_section_idx"] <= len(state["research_sections"])
    else "gather_completed_sections",
    ["build_section_with_web_research", "gather_completed_sections"]
)

builder.add_edge("build_section_with_web_research", "trigger_next_research_section")
builder.add_edge("gather_completed_sections", "trigger_next_final_section")

builder.add_conditional_edges(
    "trigger_next_final_section",
    lambda state:
    "write_final_sections"
    if state["current_final_section_idx"] <= len(state["not_research_sections"])
    else "compile_final_report",
    ["write_final_sections", "compile_final_report"]
)

'''builder.add_conditional_edges("gather_completed_sections", trigger_next_final_section,
                              ["write_final_sections", "compile_final_report"])'''

builder.add_edge("write_final_sections", "trigger_next_final_section")
builder.add_edge("compile_final_report", END)

memory = MemorySaver()

graph = builder.compile(checkpointer=memory)
