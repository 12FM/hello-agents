import sys
from pathlib import Path

from dotenv import load_dotenv

# 直接运行本文件时，将项目根目录加入模块搜索路径。
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from planner import Planner
from executor import Executor

class PlanAndSolveAgent:
    def __init__(self, llm_client):
        """
        初始化智能体，同时创建规划器和执行器实例。
        """
        self.llm_client = llm_client
        self.planner = Planner(self.llm_client)
        self.executor = Executor(self.llm_client)

    def run(self, question: str):
        """
        运行智能体的完整流程:先规划，后执行。
        """
        print(f"\n--- 开始处理问题 ---\n问题: {question}")

        # 1. 调用规划器生成计划
        plan = self.planner.plan(question)

        # 检查计划是否成功生成
        if not plan:
            print("\n--- 任务终止 --- \n无法生成有效的行动计划。")
            return

        # 2. 调用执行器执行计划
        final_answer = self.executor.execute(question, plan)

        print(f"\n--- 任务完成 ---\n最终答案: {final_answer}")



if __name__ == "__main__":
    # 1. 加载项目根目录的 .env
    load_dotenv(project_root / ".env")

    from exercises.chapter04.llmclient import HelloAgentsLLM

    # 2. 初始化大模型客户端
    llm_client = HelloAgentsLLM()

    # 3. 创建并运行智能体
    agent = PlanAndSolveAgent(llm_client)
    question = input("请输入你的问题：")
    agent.run(question)
