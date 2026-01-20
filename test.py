from langchain_core.messages import HumanMessage, AIMessage

msg = HumanMessage(content="Xin chào")
print(msg.content)
print(type(msg.content))


msg = AIMessage(
    content=[
        {"type": "text", "text": "Tôi sẽ gọi tool tìm kiếm"},
        {
            "type": "tool_call",
            "id": "call_1",
            "name": "search",
            "args": {"query": "pydantic create_model"}
        }
    ]
)

print(msg.content)
print(type(msg.content))
