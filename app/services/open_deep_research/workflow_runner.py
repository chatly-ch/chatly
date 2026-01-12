import asyncio
import json
import re
from typing import AsyncGenerator, Dict, Any, Optional

from .configuration import Configuration
from .deep_research_callback import DeepResearchCallbackHandler
from .graph import graph
from langgraph.types import interrupt, Command, Interrupt

import asyncio
from app.services.open_deep_research.graph import write_section
from app.services.open_deep_research.state import SectionState

import logging

logger = logging.getLogger()


class OpenDeepResearchRunner:
    def __init__(self, query: str, query_type: str, queue: asyncio.Queue, conversation_id: str):
        self.queue = queue
        self.query = query
        self.query_type = query_type
        self.conversation_id = conversation_id
        self.loop = asyncio.get_running_loop()

    async def send_queue_data(self, data: Dict):
        await self.queue.put({
            **data,
            "conversation_id": self.conversation_id
        })

    async def run(self, **kwargs) -> None:
        callback_handler = DeepResearchCallbackHandler(self.queue, self.conversation_id)

        inputs = {"topic": self.query}

        config = {"recursion_limit": 50,
                  "callbacks": [callback_handler],
                  "pass_callbacks": True,
                  # "search_api": search_api,
                  "configurable": {"thread_id": self.conversation_id,
                                   "msg_queue": self.queue}
                  }
        if self.query_type == "feedback":
            user_feedback = self.query

            if user_feedback.strip().lower() == "确认":
                feedback_value = True
            else:
                feedback_value = user_feedback

            async for resume_event in graph.astream(
                    Command(resume=feedback_value),
                    config
            ):

                if "__interrupt__" in resume_event:
                    interrupt_event: Interrupt = resume_event["__interrupt__"][0]
                    await self.send_queue_data({
                        "type": "interrupt",
                        "content": interrupt_event.value,
                        "need_feedback": True
                    })

            final_state = graph.get_state(config)
            report = final_state.values.get("final_report", "")

            if report and report.strip():
                await self.queue.put({
                    "type": "final_report",
                    "content": report,
                    "conversation_id": self.conversation_id
                })
            return report

        else:

            async for event in graph.astream(inputs, config):
                if "__interrupt__" in event:
                    interrupt_event: Interrupt = event["__interrupt__"][0]
                    await self.send_queue_data({
                        "type": "interrupt",
                        "content": interrupt_event.value,
                        "need_feedback": True
                    })

            final_state = graph.get_state(config)
            report = final_state.values.get("final_report", "未生成报告")
            return report

    def stream_output(self, content: str, msg_type: str):
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": msg_type,
                "content": content
            })
        )

    async def wait_for_feedback(self) -> str:
        while True:
            data = await self.queue.get()
            if (data.get("type") == "human_feedback"
                    and data.get("conversation_id") == self.conversation_id):
                self.queue.task_done()
                return data.get("content", "")
