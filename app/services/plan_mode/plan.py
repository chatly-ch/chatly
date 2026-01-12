from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.services.llm_init import llm
from app.services.plan_mode.act_output_parser import PlanOutputParser, ActOutputParser

act_parser = ActOutputParser()
plan_parser = PlanOutputParser()

planner_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """对于给定的目标，制定一个分步计划。
            不能直接回答用户问题，必须制定分步计划。
            每次都重新制定计划，该计划应包含独立的任务，若执行正确，将得出正确答案。
            不要添加任何多余的任务步骤，最后一步的结果应得到最终答案。
            确保每个步骤都包含所需的全部信息，但每个步骤不需要展示结果。
            不添加不影响结果的多余步骤。
            重要提示：格式必须符合以下要求：
            <_Plan_steps>
            1. 第一步要做的事情
            2. 第二步要做的事情
            3. ...
            </_Plan_steps>
            注意：
            1. 无论历史消息中有何种格式，都必须使用上述 <_Plan_steps> 标签包裹步骤
            2. 步骤仅需说明“做什么”，无需解释“为什么”。
            """,

        ),
        ("placeholder", "{messages}"),
    ]
)


planner = planner_prompt | llm | plan_parser



# 重新规划器提示词
replanner_prompt = ChatPromptTemplate.from_template(
    """针对给定的目标，制定一个简单的分步计划。
这个计划应包含具体的任务，确保正确执行后能得到正确答案。不要添加多余的步骤。
最后一步的结果应该是最终答案。确保每一步都包含所需的所有信息，不要跳过步骤。

你的目标是：
{input}

你原来的计划是：
{plan}

你目前已经完成的步骤是：
{past_steps}

请相应地更新你的计划。如果不需要更多步骤，可以直接将结果返回给用户。否则，请完善计划。只添加仍需要完成的步骤，不要包含已完成的步骤。
计划不可包含需要用户确认或者输入的内容。

重要提示：请将你的回应以XML返回，格式必须符合以下要求:
- 如果是直接回复用户结果：<_Response>你的回复内容</_Response>
- 如果是提供计划：
<_Plan_steps>
1. 第一步要做的事情
2. 第二步要做的事情
3. ...
</_Plan_steps>
 关键约束：
- 严格基于已完成步骤（{past_steps}），仅生成未执行的新步骤




"""
)


replanner = replanner_prompt | llm | act_parser
