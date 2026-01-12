import json
from typing import List, Union, Dict, Any
import re

from langchain_core.exceptions import OutputParserException
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field

from app.services.open_deep_research.state import Queries, SearchQuery, Sections, Section, SectionContent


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

PATTERN = r'```json\s*(.*?)\s*```'


class Response(BaseModel):
    response: str



'''class QueriesOutputParser(StrOutputParser):

    def parse(self, text: str) -> Queries:
        queries = extract_tag_content(text, "_Query")
        if queries:
            search_queries = []
            lines = queries.strip().split("\n")
            for line in lines:
                match = re.match(r"^\d+\.\s*(.+)", line.strip())
                if match:
                    search_queries.append(SearchQuery(search_query=match.group(1).strip()))
            if not search_queries:
                search_queries.append(SearchQuery(search_query=text.strip()))
            return Queries(queries=search_queries)


        print(f"QueriesOutputParser 未解析到有效内容，文本: {text}")
        raise ValueError("未找到<_Query>标签或标签内容为空")'''


class QueriesOutputParser(StrOutputParser):

    @property
    def _type(self) -> str:
        return "queries_parser"

    def parse(self, text: str) -> Queries:
        try:
            match = re.search(PATTERN, text, re.DOTALL)
            if match:
                content = match.group(1).strip()
            else:
                json_start = text.find('{')
                content = text[json_start:]



            data = json.loads(content)

            if "queries" not in data:
                raise OutputParserException("JSON数据中缺少'queries'字段")

            if not isinstance(data["queries"], list):
                raise OutputParserException("'queries'字段必须是列表类型")

            search_queries = []
            for item in data["queries"]:
                # 验证每个元素是否包含"search_query"字段
                if not isinstance(item, dict) or "search_query" not in item:
                    raise OutputParserException(f"查询项格式错误: {item}，必须包含'search_query'字段")

                search_queries.append(SearchQuery(search_query=item["search_query"].strip()))

            return Queries(queries=search_queries)

        except json.JSONDecodeError as e:
            raise OutputParserException(f"JSON解析错误: {str(e)}") from e
        except Exception as e:
            raise OutputParserException(f"转换为Queries对象失败: {str(e)}") from e


class SectionsOutputParser(StrOutputParser):

    @property
    def _type(self) -> str:
        return "sections_parser"

    def parse(self, text: str) -> Sections:

        try:
            match = re.search(PATTERN, text, re.DOTALL)
            if match:
                content = match.group(1).strip()
            else:
                json_start = text.find('{')
                content = text[json_start:]

            sections_data = json.loads(content)

            if "sections" not in sections_data:
                raise OutputParserException("JSON数据中缺少'sections'字段")

            section_objects = []
            for section_item in sections_data["sections"]:
                section_item["content"] = ""
                required_fields = ["name", "description", "research"]
                for field in required_fields:
                    if field not in section_item:
                        raise OutputParserException(f"章节缺少必要字段: {field}")

                section = Section(
                    name=section_item["name"],
                    description=section_item["description"],
                    research=section_item["research"],
                    content=section_item["content"]
                )
                section_objects.append(section)

            return Sections(sections=section_objects)

        except json.JSONDecodeError as e:
            raise OutputParserException(f"JSON解析错误: {str(e)}") from e
        except Exception as e:
            raise OutputParserException(f"转换为Sections对象失败: {str(e)}") from e


class SectionContentOutputParser(StrOutputParser):
    """用于解析章节内容的输出解析器"""

    @property
    def _type(self) -> str:
        return "section_content_parser"

    def parse(self, text: str) -> SectionContent:
        try:

            match = re.search(PATTERN, text, re.DOTALL)
            if match:
                content = match.group(1).strip()
            else:
                json_start = text.find('{')
                content = text[json_start:]

            data = json.loads(content)
            if "section_content" not in data:
                raise OutputParserException("JSON数据中缺少'section_content'字段")

            content_str = data["section_content"]

            return SectionContent(section_content=content_str)

        except json.JSONDecodeError as e:
            raise OutputParserException(f"JSON解析错误: {str(e)}") from e
        except Exception as e:
            raise OutputParserException(f"章节内容解析失败: {str(e)}") from e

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



