from model import *
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from manager import *
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import pickle
from langchain_openai import ChatOpenAI

class Agent:
    def __init__(
            self,
            ws_connect: WebSocket | None = None
        ):
        self.start_step = 1
        self.ws_connect = ws_connect

        self.llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0.2)
        
        # dang bi thieu
        self._message_manager = MessageManager(
            SystemMessage(system_prompt=system_prompt),
            # state=state
        )
        self.state = 0

    async def run(self):
        max_steps = 5
        exit_reason = "completed"
        try:
            for current_step in range(self.start_step, max_steps):
                print(f"\n--- 🏁 STARTING STEP {current_step} ---")
                await self.step(current_step)
        except Exception as e:
            print("Agent run error:", e)
            exit_reason = "error"

        finally:
            if exit_reason == "completed":
                print("\n✅ Agent run completed successfully.")
                await self.ws_connect.send_json({"status": "testcase_done"})

    async def step(self, step_number: int):
        # nhận state, quyết định action, gửi action, nhận kết quả...
        await self.ws_connect.send_json({"status": "request_state"})
        response = await self.ws_connect.receive_bytes()

        # nhận state từ websocket
        state_bytes = response.get("bytes")
        state = pickle.loads(state_bytes)
        self._message_manager.add_state_message(state)

        # quyết định action tiếp theo
        messages = self._message_manager.get_messages()
        model_output = await self.get_next_action(messages)

        # gửi action qua websocket
        action_payload = {
            "status": "server_actions",
            "data": [action.model_dump() for action in model_output.actions],
            "step_number": step_number
        }
        await self.ws_connect.send_json(action_payload)
        
        # cập nhật message manager
        self.state += 1
        self._message_manager._remove_last_state_message()
        self._message_manager.add_model_output(model_output)

        # receive action results
        action_results = await self.multi_act()
        for res in action_results:
            self._message_manager.add_action_result(res)

    async def get_next_action(self, input_messages: list[BaseMessage]) -> AgentOutput:
        # Gọi model để lấy action tiếp theo
        structured_llm = self.llm.with_structured_output(AgentOutput, include_raw=True, method="function_calling")
        try:
            response: AgentOutput = await structured_llm.ainvoke(input_messages)
            parsed = response['parsed']
            return parsed
        except Exception as e:
            print("Get next action error:", e)
            raise e

    async def multi_act(self) -> List[ActionModel]:
        await self.ws_connect.send_json({"status": "request_action_results"})
        action_result_data = await self.ws_connect.receive_json()
        action_results = action_result_data["action_results"]
        converted_results = []
        for res in action_results:
            if isinstance(res, dict):
                try:
                    converted_results.append(ActionResult(**res))
                except Exception as e:
                    converted_results.append(ActionResult(error="Invalid action result format", include_in_memory=False))
            else:
                converted_results.append(res)
        if converted_results[-1].is_done or converted_results[-1].error:
            pass
        return converted_results


