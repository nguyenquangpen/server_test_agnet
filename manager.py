from model import *
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from config import system_prompt
from browser.views import BrowserState
from utils import count_text_tokens

class MessageManager:
    def __init__(self, system_prompt: SystemMessage, state: MessageManagerState = MessageManagerState()):
        self.system_prompt = system_prompt
        self.state = state
    
    def _init_messages(self):
        self._add_message_with_tokens(self.system_prompt, message_type='init')

    # fix lai do state va model_ouput bi trung logic (2 thang nay phai khacs nhau)
    def add_state_message(self, state: BrowserState):
        message = HumanMessage(content=state.json())
        self._add_message_with_tokens(message, message_type='browser_state')

    def add_model_output(self, output: AgentOutput):
        message = AIMessage(content=output.json())
        self._add_message_with_tokens(message, message_type='model_output')

    def add_action_result(self, result: ActionResult):
        message = HumanMessage(content=result.json())
        self._add_message_with_tokens(message, message_type='action_result')

    def get_messages(self) -> list[BaseMessage]:
        msg = [m.message for m in self.state.history.messages]
        return msg
    
    def _remove_last_state_message(self) -> None:
        self.state.history.remove_last_message()

    def _count_tokens(self, messages: BaseMessage):
        token = 0
        if isinstance(messages.content, list):
            for msg in messages.content:
                if isinstance(msg, dict) and 'text' in msg:
                    token += count_text_tokens(msg['text'])
        else:
            msg = messages.content
            if hasattr(msg, 'tool_calls'):
                msg += str(messages.tool_calls)
                token += count_text_tokens(msg)
        return token

    def _add_message_with_tokens(self, message: BaseMessage, position: int | None= None, message_type: str | None= None): 
        # add setting filter sensitive data here
        token = self._count_tokens(message)
        metadata = MessageMetadata(token=token, message_type=message_type)
        self.state.history.add_message(message, metadata, position)

