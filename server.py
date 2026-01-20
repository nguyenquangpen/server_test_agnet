import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import json
import uvicorn

app = FastAPI()

"""
    config prompt, manager message history... 
"""

@app.websocket("/ws/agent_pool")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_json()

            ws_type = message.get("type")

            if ws_type == "init":
                await websocket.send_json({"status": "Done"})

            elif ws_type == "run":
                pass

            elif ws_type == "end":
                await websocket.send_json({"status": "Session ended"})
                await websocket.close()
                break

                
    except WebSocketDisconnect:
        print("Client disconnected")

    except Exception as e:
        print("WebSocket error:", e)
        await websocket.close()


if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )