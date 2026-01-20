import hashlib

from cwagent.ais.agent.models import DOMHistoryElement
from cwagent.ais.browser.context import enhanced_css_selector_for_element
from cwagent.ais.dom.models import DOMElementNode, HashedDomElement


def parent_branch_path_hash(parent_branch_path: list[str]) -> str:
    parent_branch_path_string = '/'.join(parent_branch_path)
    return hashlib.sha256(parent_branch_path_string.encode()).hexdigest()

def attributes_hash(attributes: dict[str, str]) -> str:
    attributes_string = ''.join(f'{key}={value}' for key, value in attributes.items())
    return hashlib.sha256(attributes_string.encode()).hexdigest()

def xpath_hash(xpath: str) -> str:
    return hashlib.sha256(xpath.encode()).hexdigest()

def convert_dom_element_to_history_element(dom_element: DOMElementNode) -> DOMHistoryElement:
    return DOMHistoryElement(
        dom_element.tag_name,
        dom_element.xpath,
        dom_element.highlight_index,
        get_parent_branch_path(dom_element),
        dom_element.attributes,
        dom_element.shadow_root,
        css_selector=enhanced_css_selector_for_element(dom_element),
        page_coordinates=dom_element.page_coordinates,
        viewport_coordinates=dom_element.viewport_coordinates,
        viewport_info=dom_element.viewport_info,
    )

def get_parent_branch_path(dom_element: DOMElementNode) -> list[str]:
    parents: list[DOMElementNode] = []
    current_element: DOMElementNode = dom_element
    while current_element.parent is not None:
        parents.append(current_element)
        current_element = current_element.parent

    parents.reverse()
    return [parent.tag_name for parent in parents]

def hash_dom_element(dom_element: DOMElementNode) -> HashedDomElement:
    return HashedDomElement(
        parent_branch_path_hash(get_parent_branch_path(dom_element)),
        attributes_hash(dom_element.attributes),
        xpath_hash(dom_element.xpath)
    )
