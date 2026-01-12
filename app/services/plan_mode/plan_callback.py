import asyncio
import json
import re
from typing import List, Dict, Tuple
import logging

from langchain_core.agents import AgentAction
from langchain_core.callbacks import AsyncCallbackHandler, BaseCallbackHandler
from langchain_core.messages import ToolMessage
from langchain_core.outputs import LLMResult

logger = logging.getLogger()


class PlanCallbackHandler(AsyncCallbackHandler):
    def __init__(self, queue: asyncio.Queue, conversation_id: str):
        self.queue = queue
        self.conversation_id = conversation_id
        #self.mode = mode
        self.current_thought = ""
        self.intermediate_steps: List[Dict] = []
        self.loop = asyncio.get_running_loop()
        self.in_think = False
        self.end_think = False
        self.in_plan = False
        self.end_plan = False
        self.in_thought = False
        self.end_thought = False
        self.in_action = False
        self.end_action = False
        self.in_observation = False
        self.end_observation = False
        self.in_final_answer = False
        self.end_final_answer = False
        self.in_response = False
        self.end_response = False
        self.token_buffer = ""
        self.think_end_marker = '\n<_'
        self.token_record = ''


    async def send_queue_data(self, data: Dict):
        await self.queue.put({
            **data,
            "conversation_id": self.conversation_id
        })

    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.token_buffer += token
        print(f"{token}", end="")

        #self.token_record += token
        current_token_buffer = self.token_buffer

        # thinking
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
        #todo reduce loop
        if self.end_think:
            # plan
            if not self.end_plan:
                self.in_plan, self.token_buffer, self.end_plan = self.handle_tag_processing(
                       current_token_buffer,
                    token,
                    "Plan_steps",
                    self.in_plan,
                    'plan'
                )
                if self.in_plan:
                    return

            # thought
            if not self.end_thought:
                self.in_thought, self.token_buffer, self.end_thought = self.handle_tag_processing(
                    current_token_buffer,
                    token,
                    "Thought",
                    self.in_thought,
                    'thought'
                )
                if self.in_thought:
                    return

            # action
            if not self.end_action:
                self.in_action, self.token_buffer, self.end_action = self.handle_tag_processing(
                    current_token_buffer,
                    token,
                    "Action",
                    self.in_action,
                    'action'
                )
                if self.in_action:
                    return
            # observation
            if not self.end_observation:
                self.in_observation, self.token_buffer, self.end_observation = self.handle_tag_processing(
                    current_token_buffer,
                    token,
                    "Observation",
                    self.in_observation,
                    'observation'
                )
                if self.in_observation:
                    return
            # final_answer
            if not self.end_final_answer:
                self.in_final_answer, self.token_buffer, self.end_final_answer = self.handle_tag_processing(
                    current_token_buffer,
                    token,
                    "Final_answer",
                    self.in_final_answer,
                    'step_answer'
                )
                if self.in_final_answer:
                    return

            # response
            if not self.end_response:
                self.in_response, self.token_buffer, self.end_response = self.handle_tag_processing(
                    current_token_buffer,
                    token,
                    "Response",
                    self.in_response,
                    'final_answer'
                )
                if self.in_response:
                    return

        # plan
        '''if not self.in_plan and self.plan_start_marker in current_token_buffer:
            self.in_plan = True
            start_idx = current_token_buffer.index(self.plan_start_marker) + len(self.plan_start_marker)
            initial_plan_token = current_token_buffer[start_idx:]
            self.token_buffer = ""
            if initial_plan_token:
                if self.plan_end_marker[0] in initial_plan_token:
                    last_index = initial_plan_token.rindex(self.plan_end_marker[0])
                    last_token = initial_plan_token[last_index:]
                    if last_token in self.plan_end_marker:
                        initial_plan_token = initial_plan_token[:last_index]
                    self.token_buffer = last_token
            self.stream_output(initial_plan_token, 'plan')
            return

        if self.in_plan:
            if self.plan_end_marker in current_token_buffer:
                self.in_plan = False
                end_idx = current_token_buffer.index(self.plan_end_marker)
                final_plan_token = current_token_buffer[:end_idx]
                if final_plan_token:
                    self.stream_output(final_plan_token, 'plan')
                return
            elif self.plan_end_marker[0] in current_token_buffer:
                last_index = current_token_buffer.rindex(self.plan_end_marker[0])
                last_token = current_token_buffer[last_index:]
                self.token_buffer = ""
                if last_token in self.plan_end_marker:
                    plan_token = current_token_buffer[:last_index]
                    if plan_token:
                        self.stream_output(plan_token, 'plan')
                    self.token_buffer = last_token
                return
            self.stream_output(token, 'plan')
            self.token_buffer = ""'''

        '''# thought
        if not self.in_thought and self.thought_start_marker in current_token_buffer:
            self.in_thought = True
            start_idx = current_token_buffer.index(self.thought_start_marker) + len(self.thought_start_marker)
            initial_thought_token = current_token_buffer[start_idx:]
            self.token_buffer = ""
            if initial_thought_token:
                if self.thought_end_marker[0] in initial_thought_token:
                    last_index = initial_thought_token.rindex(self.thought_end_marker[0])
                    last_token = initial_thought_token[last_index:]
                    if last_token in self.thought_end_marker:
                        initial_thought_token = initial_thought_token[:last_index]
                        self.token_buffer = last_token
            self.stream_output(initial_thought_token, 'thought')
            return


        if self.in_thought:
            if self.thought_end_marker in current_token_buffer:
                self.in_thought = False
                end_idx = current_token_buffer.index(self.thought_end_marker)
                final_thought_token = current_token_buffer[:end_idx]
                if final_thought_token:
                    self.stream_output(final_thought_token, 'thought')
                return
            elif self.thought_end_marker[0] in current_token_buffer:
                last_index = current_token_buffer.rindex(self.thought_end_marker[0])
                last_token = current_token_buffer[last_index:]
                self.token_buffer = ""
                if last_token in self.thought_end_marker:
                    thought_token = current_token_buffer[:last_index]
                    if thought_token:
                        self.stream_output(thought_token, 'thought')
                    self.token_buffer = last_token
                return
            self.stream_output(token, 'thought')
            self.token_buffer = ""
            return'''

    def stream_output(self, content: str, type: str):
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": type,
                "content": content
            })
        )

    def handle_tag_processing(self, current_token_buffer: str, token: str, target_tag: str,
                              in_tag: bool, tag_type: str) -> Tuple[bool, str, bool]:

        start_marker = re.escape(f"<_{target_tag}>")
        end_marker = re.escape(f"</_{target_tag}>")

        if not in_tag and start_marker in current_token_buffer:
            in_tag = True
            start_idx = current_token_buffer.index(start_marker) + len(start_marker)
            initial_token = current_token_buffer[start_idx:]
            new_buffer = ""

            if initial_token:
                if end_marker[0] in initial_token:
                    last_index = initial_token.rindex(end_marker[0])
                    last_token = initial_token[last_index:]
                    if last_token in end_marker:
                        initial_token = initial_token[:last_index]
                    new_buffer = last_token

            self.stream_output(initial_token, tag_type)
            return in_tag, new_buffer, False

        if in_tag:
            if end_marker in current_token_buffer:
                in_tag = False
                end_idx = current_token_buffer.index(end_marker)
                final_token = current_token_buffer[:end_idx]
                if final_token:
                    self.stream_output(final_token, tag_type)
                return in_tag, current_token_buffer, True

            # 检测到结束标记的第一个字符
            elif end_marker[0] in current_token_buffer:
                last_index = current_token_buffer.rindex(end_marker[0])
                last_token = current_token_buffer[last_index:]
                new_buffer = ""

                if last_token in end_marker:
                    tag_token = current_token_buffer[:last_index]
                    if tag_token:
                        self.stream_output(tag_token, tag_type)
                    new_buffer = last_token

                return in_tag, new_buffer, False

            self.stream_output(token, tag_type)
            return in_tag, "", False
        return in_tag, current_token_buffer, False

    def on_llm_end(self, response: LLMResult, **kwargs) -> None:
        self.end_think = False
        self.token_buffer = ""
        self.end_plan = False
        self.end_thought = False
        self.end_action = False
        self.end_observation = False
        self.end_final_answer = False
        self.end_response = False

    '''def on_agent_action(self, action: AgentAction, **kwargs) -> None:
        self.in_plan = False
        logger.info(f"🔧 准备使用工具: {action.tool}")
        logger.info(f"📝 工具输入: {action.tool_input}")
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": "action",
                # "step": self.step,
                "content": f"使用工具：{action.tool}，工具输入参数：{action.tool_input}。"
            })
        )

    def on_tool_start(self, serialized, input_str, **kwargs) -> None:
        tool_name = serialized.get('name', '未知工具')
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": "action",
                "content": f"使用工具：{tool_name}，工具输入参数：{input_str}。"
            })
        )

    def on_tool_end(self, output: ToolMessage, **kwargs) -> None:
        raw_output = output.content.strip() if output.content else "工具未返回有效内容"

        try:
            parsed_output = json.loads(raw_output)
            output_str = json.dumps(parsed_output, ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            # 非 JSON 格式则直接使用原始字符串
            output_str = raw_output
        self.loop.call_soon_threadsafe(
            asyncio.create_task,
            self.send_queue_data({
                "type": "observation",
                "content": output_str
            })
        )'''
