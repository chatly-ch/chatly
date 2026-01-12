from typing import Union

from langchain.agents.agent import AgentOutputParser
from langchain.schema import AgentAction, AgentFinish, OutputParserException
import re

class CustomAgentOutputParser(AgentOutputParser):
    def parse(self, text: str):
        try:
            return extract_tag_content(text, '_Final_answer')

        except OutputParserException as e:
            f"XML 解析失败：\n\n"
            f"\n错误: {e}\n你的输出: {text}"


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

    else:
        all_matches = re.findall(pattern, original_text)
        return [content.strip() for content in all_matches]