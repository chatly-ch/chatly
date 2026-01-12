import json
from typing import List, Union, Dict, Any
import re

from langchain_core.exceptions import OutputParserException
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field


def extract_tag_content(original_text: str, target_tag: str, is_single: bool = True) -> Union[str, list, None]:
    """
    从文本中提取指定标签的内容

    Args:
        original_text: 原始文本
        target_tag: 目标标签名称
        is_single: 是否只提取第一个匹配项

    Returns:
        如果is_single为True，返回第一个匹配的内容字符串或None；
        如果is_single为False，返回所有匹配内容的列表
    """
    tag_start = re.escape(f"<{target_tag}>")
    tag_end = re.escape(f"</{target_tag}>")

    last_tag_start = original_text.rfind(tag_start)

    if last_tag_start != -1:
        original_text = original_text[last_tag_start:]

    pattern = rf'\s*{tag_start}\s*([\s\S]*?)\s*{tag_end}\s*'

    if is_single:
        matches = re.findall(pattern, original_text, re.DOTALL)

        if matches:
            return matches[-1].strip()
        return None
        #match_result = re.search(pattern, original_text)
        #if not match_result:
            #return None
        #return match_result.group(1).strip()
    else:
        all_matches = re.findall(pattern, original_text)
        return [content.strip() for content in all_matches]

class Plan(BaseModel):
    """Plan to follow in future"""
    steps: List[str] = Field(
        description="different steps to follow, should be in sorted order"
    )


class Response(BaseModel):
    response: str


class Act(BaseModel):
    action: Union[Response, Plan] = Field(
        description="要执行的动作。如果可以回复用户，使用Response；如果需要继续调用工具，使用Plan。"
    )


class ActOutputParser(StrOutputParser):

    @property
    def _type(self) -> str:
        return "act_parser"

    def parse(self, text: str) -> Act:
        plan_steps = extract_tag_content(text, "_Plan_steps")
        if plan_steps:
            steps = []
            lines = plan_steps.strip().split("\n")
            for line in lines:
                match = re.match(r"^\d+\.\s*(.+)", line.strip())
                if match:
                    steps.append(match.group(1).strip())
            if not steps:
                steps.append(text.strip())
            return Act(action=Plan(steps=steps))
        response = extract_tag_content(text, "_Response")
        if response:
            return Act(action=Response(response=response))

        print(f"ActOutputParser 未解析到有效内容，文本: {text}")
        return Act(action=Response(response="无法生成有效响应，请重试。"))





class PlanOutputParser(StrOutputParser):

    @property
    def _type(self) -> str:
        return "plan_parser"

    def parse(self, text: str) -> Plan:
        steps = []
        plan_steps = extract_tag_content(text, "_Plan_steps")
        lines = plan_steps.strip().split("\n")

        for line in lines:
            match = re.match(r"^\d+\.\s*(.+)", line.strip())
            if match:
                steps.append(match.group(1).strip())
        if not steps:
            steps.append(text.strip())
        return Plan(steps=steps)



