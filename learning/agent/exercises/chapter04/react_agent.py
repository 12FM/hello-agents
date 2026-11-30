import json
from typing import Any

from llmclient import HelloAgentsLLM
from tool_executor import ToolExecutor, ToolInputError


REACT_JSON_PROMPT_TEMPLATE = """
你是一个可以调用外部工具的助手。

可用工具：
{tools}

每轮只输出一个 JSON 对象，不要加 Markdown 代码围栏或其他说明。
如需调用工具，返回：
{{"thought": "简述下一步", "action": "tool", "tool_name": "Search", "tool_input": "搜索词"}}
如果需要计算算式且有 Calculator 工具，使用 Calculator，参数只填算式。
如已得到答案，返回：
{{"thought": "简述完成原因", "action": "finish", "answer": "最终答案"}}
所有字段值都必须是字符串，工具名必须与可用工具列表一致。
如果执行历史里的观察指出参数错误，请参考该工具的输入说明修正后再试。

用户问题：{question}
执行历史：
{history}
"""


class ReActAgent:
    def __init__(
        self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5
    ):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []

    def run(self, question: str) -> str | None:
        self.history = []
        for step in range(1, self.max_steps + 1):
            print(f"--- 第 {step} 步 ---")
            prompt = REACT_JSON_PROMPT_TEMPLATE.format(
                tools=self.tool_executor.getAvailableTools(),
                question=question,
                history="\n".join(self.history),
            )
            response = self.llm_client.think(
                messages=[{"role": "user", "content": prompt}]
            )
            if not response:
                print("错误：LLM 未能返回有效响应。")
                return None

            try:
                result = self._parse_output(response)
            except ValueError as exc:
                correction = f"输出格式错误：{exc}。请按模板重新输出一个 JSON 对象。"
                print(correction)
                self.history.append(correction)
                continue

            if result["thought"]:
                print(f'思考：{result["thought"]}')
            if result["action"] == "finish":
                answer = result["answer"]
                print(f"🎉 最终答案：{answer}")
                return answer

            tool_name = result["tool_name"]
            tool_input = result.get("tool_input")
            print(f"🎬 行动：{tool_name}[{tool_input}]")
            tool_function = self.tool_executor.getTool(tool_name)
            if tool_function is None:
                observation = f"未找到工具 {tool_name}，请从可用工具列表选择。"
            else:
                try:
                    if not isinstance(tool_input, str) or not tool_input.strip():
                        raise ToolInputError("参数必须是非空字符串")
                    observation = tool_function(tool_input)
                except ToolInputError as exc:
                    submitted_input = json.dumps(tool_input, ensure_ascii=False)
                    description = self.tool_executor.getToolDescription(tool_name)
                    observation = (
                        f"{tool_name} 参数错误：{exc}\n"
                        f"收到的参数：{submitted_input}\n"
                        f"工具输入说明：{description}\n请修正参数后重试。"
                    )

            print(f"👀 观察：{observation}")
            self.history.append(f"Action: {json.dumps(result, ensure_ascii=False)}")
            self.history.append(f"Observation: {observation}")

        print("已达到最大步数，流程终止。")
        return None

    @staticmethod
    def _parse_output(text: str) -> dict[str, Any]:
        """解析 JSON，并验证当前动作所需的字段。"""
        try:
            result = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError("回复必须是单独的合法 JSON 对象") from exc

        if not isinstance(result, dict):
            raise ValueError("JSON 顶层必须是对象")
        if not isinstance(result.get("thought"), str):
            raise ValueError("thought 必须是字符串")

        action = result.get("action")
        if action == "tool":
            required_field = "tool_name"
        elif action == "finish":
            required_field = "answer"
        else:
            raise ValueError("action 必须是 tool 或 finish")

        value = result.get(required_field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{required_field} 必须是非空字符串")
        return result


# 原版：正则解析实现（保留供对照）
# # ReAct 提示词模板
# REACT_PROMPT_TEMPLATE = """
# 请注意，你是一个有能力调用外部工具的智能助手。
#
# 可用工具如下:
# {tools}
#
# 请严格按照以下格式进行回应:
#
# Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
# Action: 你决定采取的行动，必须是以下格式之一:
# - `{{tool_name}}[{{tool_input}}]`:调用一个可用工具。
# - `Finish[最终答案]`:当你认为已经获得最终答案时。
# - 当你收集到足够的信息，能够回答用户的最终问题时，你必须在Action:字段后使用 Finish[最终答案] 来输出最终答案。
#
# 现在，请开始解决以下问题:
# Question: {question}
# History: {history}
# """
# from llmclient import *
# from tool_executor import *
# import re
# class ReActAgent:
#     def __init__(self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5):
#         self.llm_client = llm_client
#         self.tool_executor = tool_executor
#         self.max_steps = max_steps
#         self.history = []
#
#     def run(self, question: str):
#         """
#         运行ReAct智能体来回答一个问题。
#         """
#         self.history = []  # 每次运行时重置历史记录
#         current_step = 0
#
#         while current_step < self.max_steps:
#             current_step += 1
#             print(f"--- 第 {current_step} 步 ---")
#
#             # 1. 格式化提示词
#             tools_desc = self.tool_executor.getAvailableTools()
#             history_str = "\n".join(self.history)
#             prompt = REACT_PROMPT_TEMPLATE.format(
#                 tools=tools_desc,
#                 question=question,
#                 history=history_str
#             )
#
#             # 2. 调用LLM进行思考
#             messages = [{"role": "user", "content": prompt}]
#             response_text = self.llm_client.think(messages=messages)
#
#             if not response_text:
#                 print("错误:LLM未能返回有效响应。")
#                 break
#             # 3. 解析LLM的输出
#             thought, action = self._parse_output(response_text)
#
#             if thought:
#                 print(f"思考: {thought}")
#
#             if not action:
#                 print("警告:未能解析出有效的Action，流程终止。")
#                 break
#
#             # 4. 执行Action
#             if action.startswith("Finish"):
#                 # 如果是Finish指令，提取最终答案并结束
#                 final_answer = re.match(r"Finish\[(.*)\]", action).group(1)
#                 print(f"🎉 最终答案: {final_answer}")
#                 return final_answer
#
#             tool_name, tool_input = self._parse_action(action)
#             if not tool_name or not tool_input:
#                 # ... 处理无效Action格式 ...
#                 continue
#
#             print(f"🎬 行动: {tool_name}[{tool_input}]")
#
#             tool_function = self.tool_executor.getTool(tool_name)
#             if not tool_function:
#                 observation = f"错误:未找到名为 '{tool_name}' 的工具。"
#             else:
#                 observation = tool_function(tool_input)  # 调用真实工具
#
#                 # (这段逻辑紧随工具调用之后，在 while 循环的末尾)
#             print(f"👀 观察: {observation}")
#
#                 # 将本轮的Action和Observation添加到历史记录中
#             self.history.append(f"Action: {action}")
#             self.history.append(f"Observation: {observation}")
#
#                 # 循环结束
#         print("已达到最大步数，流程终止。")
#         return None
#
#     # (这些方法是 ReActAgent 类的一部分)
#     def _parse_output(self, text: str):
#         """解析LLM的输出，提取Thought和Action。
#         """
#         # Thought: 匹配到 Action: 或文本末尾
#         thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
#         # Action: 匹配到文本末尾
#         action_match = re.search(r"Action:\s*(.*?)$", text, re.DOTALL)
#         thought = thought_match.group(1).strip() if thought_match else None
#         action = action_match.group(1).strip() if action_match else None
#         return thought, action
#
#     def _parse_action(self, action_text: str):
#         """解析Action字符串，提取工具名称和输入。
#         """
#         match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
#         if match:
#             return match.group(1), match.group(2)
#         return None, None


if __name__ == "__main__":
    from pathlib import Path
    from dotenv import load_dotenv
    from math_tool import MathTools
    from search_tool import search

    # 1. 加载项目根目录的 .env
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")

    # 2. 初始化大模型客户端
    llm_client = HelloAgentsLLM()

    # 3. 创建工具箱并注册搜索和计算工具
    tool_executor = ToolExecutor()
    tool_executor.registerTool(
        "Search",
        "网页搜索工具。查询实时信息或外部事实时，传入一条非空的搜索词。",
        search,
    )
    math_tools = MathTools()
    tool_executor.registerTool(
        "Calculator",
        "传入一个非空的数学算式字符串。乘法用 *，除法用 /，例如 (123 + 456) * 789 / 12。",
        math_tools.calculate,
    )

    # 4. 创建并运行智能体
    agent = ReActAgent(llm_client, tool_executor)
    question = input("请输入你的问题：")
    agent.run(question)
