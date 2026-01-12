import asyncio
import re
from typing import List, Dict, Tuple
import logging

from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.outputs import LLMResult

logger = logging.getLogger()


class DeepResearchCallbackHandler(AsyncCallbackHandler):
    def __init__(self, queue: asyncio.Queue, conversation_id: str):
        self.queue = queue
        self.conversation_id = conversation_id
        self.current_thought = ""
        self.intermediate_steps: List[Dict] = []
        self.loop = asyncio.get_running_loop()
        self.in_think = False
        self.end_think = False
        self.token_buffer = ""
        self.think_end_marker = '\n{\n'
        self.token_record = ''

    async def send_queue_data(self, data: Dict):
        await self.queue.put({
            **data,
            "conversation_id": self.conversation_id
        })

    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.token_buffer += token
        print(f"{token}", end="")

        current_token_buffer = self.token_buffer

        if not self.in_think and not self.end_think:

            self.in_think = True
            initial_think_token = current_token_buffer
            self.token_buffer = ""
            if initial_think_token:
                if self.think_end_marker[0] in initial_think_token:
                    last_index = initial_think_token.rindex(self.think_end_marker[0])
                    last_token = initial_think_token[last_index:]
                    if last_token in self.think_end_marker:
                        initial_think_token = initial_think_token[:last_index]
                        self.token_buffer = last_token

                self.stream_output(initial_think_token, 'thinking')
            return

        if self.in_think and not self.end_think:
            if self.think_end_marker in current_token_buffer:
                self.in_think = False
                self.end_think = True
                end_idx = current_token_buffer.index(self.think_end_marker)
                final_think_token = current_token_buffer[:end_idx]
                if final_think_token:
                    self.stream_output(final_think_token, 'thinking')
                return
            elif self.think_end_marker[0] in current_token_buffer:
                last_index = current_token_buffer.rindex(self.think_end_marker[0])
                last_token = current_token_buffer[last_index:]
                self.token_buffer = ""
                if last_token in self.think_end_marker:
                    think_token = current_token_buffer[:last_index]
                    if think_token:
                        self.stream_output(think_token, 'thinking')
                    self.token_buffer = last_token
                    return
            self.stream_output(token, 'thinking')
            self.token_buffer = ""
            return



    def stream_output(self, content: str, msg_type: str):
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": msg_type,
                "content": content
            })
        )



    def on_llm_end(self, response: LLMResult, **kwargs) -> None:
        self.end_think = False
        self.token_buffer = ""

