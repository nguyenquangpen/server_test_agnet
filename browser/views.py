from dataclasses import field
from typing import Optional

from pydantic import BaseModel

from cwagent.ais.agent.models import TabInfo
from cwagent.ais.dom.models import DOMState


class BrowserState(BaseModel, DOMState):
    url: str
    title: str
    tabs: list[TabInfo]
    screenshot: Optional[str] = None
    pixels_above: int = 0
    pixels_below: int = 0
    browser_errors: list[str] = field(default_factory=list)
