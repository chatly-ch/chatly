from langchain.agents.agent import AgentOutputParser
from langchain.schema import AgentFinish, OutputParserException
import re

PATTERN = rf'\s*<_Final_answer>\s*([\s\S]*?)\s*</_Final_answer>\s*'


def _parse_fallback_format(text: str):
    final_match = re.search(r"Final Answer:\s*(.+)", text, re.DOTALL)
    if final_match:
        return AgentFinish(
            return_values={"output": final_match.group(1).strip()},
            log=text
        )
    raise OutputParserException(
        f"无法解析Final Answer：\n\n"
        f"\n\n你的输出: {text}"
    )


class ReactCustomOutputParser(AgentOutputParser):
    def parse(self, text: str):

        matches = re.findall(PATTERN, text, re.DOTALL)

        if matches:
            return AgentFinish(
                return_values={"output": matches[-1].strip()},
                log=f"Final Answer: {matches[-1].strip()}"
            )
        else:
            _parse_fallback_format(text)
        raise OutputParserException(
            f"无法解析Final Answer：\n\n"
            f"\n\n你的输出: {text}"
        )
