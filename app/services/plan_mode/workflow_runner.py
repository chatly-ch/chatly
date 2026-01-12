import asyncio
import json
import re
from typing import List, Dict, Union
from .graph import app


from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import AgentAction, AgentFinish
import logging

from .plan_callback import PlanCallbackHandler

logger = logging.getLogger()


def extract_tag_content(original_text: str, target_tag: str, is_single: bool = True) -> Union[str, list, None]:
    tag_start = re.escape(f"<{target_tag}>")
    tag_end = re.escape(f"</{target_tag}>")
    pattern = rf'{tag_start}([\s\S]*?){tag_end}'

    if is_single:
        match_result = re.search(pattern, original_text)
        if not match_result:
            return None
        cleaned_content = match_result.group(1).strip()
        return cleaned_content
    else:
        all_matches = re.findall(pattern, original_text)
        cleaned_list = [content.strip() for content in all_matches]
        return cleaned_list


class WorkFlowRunner:
    def __init__(self, query: str, queue: asyncio.Queue, conversation_id: str):
        self.queue = queue
        self.query = query
        self.conversation_id = conversation_id
        self.loop = asyncio.get_running_loop()

    async def send_queue_data(self, data: Dict):
        await self.queue.put({
            **data,
            "conversation_id": self.conversation_id
        })

    async def run(self, **kwargs) -> None:
        callback_handler = PlanCallbackHandler(self.queue, self.conversation_id)

        inputs = {"input": self.query}

        config = {"recursion_limit": 50,
                  "callbacks": [callback_handler],
                  "pass_callbacks": True,
                  "configurable": {"thread_id": self.conversation_id,
                  "msg_queue": self.queue}
                  }

        async for event in app.astream(inputs, config=config):
            for k, v in event.items():
                if k != "__end__":
                    print(v)
                    if isinstance(v, dict) and "response" in v:
                        final_response = v["response"]
                    elif isinstance(v, str):
                        final_response = v
        return final_response


    def stream_output(self, content: str, msg_type: str):
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": msg_type,
                "content": content
            })
        )


