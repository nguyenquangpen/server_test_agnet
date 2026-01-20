from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from dataclasses import field
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage

class AgentBrain(BaseModel):
    evaluation_previous_goal: str
    memory: str
    next_goal: str

class ActionModel(BaseModel):
    name: str
    args: Dict[str, Any]

class TabInfo(BaseModel):
    page_id: int
    url: str
    title: str
    parent_page_id: Optional[int] = None

class BrowserState(BaseModel):
    url: str
    title: str
    tabs: list[TabInfo]
    screenshot: Optional[str] = None
    pixels_above: int = 0
    pixels_below: int = 0
    browser_errors: list[str] = field(default_factory=list)

class AgentOutput(BaseModel):
    current_state : AgentBrain
    actions: list[ActionModel] = Field(
        ...,
        description="List of actions the agent should take based on the current state",
        json_schema_extra={"min_items": 1}
    )

class ActionResult(BaseModel):
    is_done: Optional[bool] = False
    success: Optional[bool] = None
    extracted_content: Optional[str] = None
    error: Optional[str] = None
    include_in_memory: bool = False

class ValidationResult(BaseModel):
    is_valid: bool
    reason: str

class MessageMetadata(BaseModel):
    token = 0
    message_type: str | None = None

class ManagedMessage(BaseModel):
    message: BaseMessage
    metadata: MessageMetadata = Field(default_factory=MessageMetadata)

    model_config = ConfigDict(arbitrary_types_allowed=True)

class MessageHistory(BaseModel):
    messages: List[ManagedMessage] = Field(default_factory=list)
    current_token: int = 0

    model_config = ConfigDict(arbitrary_types_allowed=True)

    def add_message(self, message: BaseMessage, metadata: MessageMetadata, position: int | None = None):
        if position is None:
            self.messages.append(ManagedMessage(messages=message, metadata=metadata))
        else:
            self.messages.insert(position, ManagedMessage(messages=message, metadata=metadata))
        self.current_token += metadata.token
    
    def remove_last_message(self) -> None:
        for i in range(len(self.messages)-1, -1, -1):
            msg = self.messages[i]
            if isinstance(msg, HumanMessage):
                self.current_token -= msg.metadata.token
                self.messages.pop(i)
                return

class MessageManagerState(BaseModel):
    history: MessageHistory = Field(default_factory=MessageHistory)
    tool_id: int = 1
    model_config = ConfigDict(arbitrary_types_allowed=True)
