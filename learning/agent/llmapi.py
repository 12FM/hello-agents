"""DeepSeek 官方 HTTP 接口客户端。"""
import os

import requests


class DeepSeekClient:
    """从环境变量读取密钥，通过 requests 调用 DeepSeek。"""

    def __init__(self, model: str = "deepseek-flash", api_key: str | None = None,
                 base_url: str = "https://api.deepseek.com"):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._api_key = os.environ.get("DEEPSEEK_API_KEY") or api_key
        if not self._api_key or self._api_key.startswith("YOUR_"):
            raise ValueError("请在 PyCharm 运行配置中设置 DEEPSEEK_API_KEY 环境变量。")

    def generate_response(self, prompt: str, system_prompt: str) -> str:
        """调用 DeepSeek Chat Completions API，返回回答正文。"""
        print("正在调用 DeepSeek...")
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self._api_key}",
                         "Content-Type": "application/json"},
                json={"model": self.model, "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}], "stream": False},
                timeout=60,
            )
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                return "错误:DeepSeek 返回了空内容。"
            print("DeepSeek 响应成功。")
            return answer
        except requests.HTTPError as error:
            status = error.response.status_code if error.response is not None else "未知"
            print(f"DeepSeek 请求失败，HTTP 状态码: {status}")
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as error:
            # 不输出完整请求或响应，避免敏感信息进入日志。
            print(f"DeepSeek 调用失败: {type(error).__name__}")
        return "错误:调用 DeepSeek 服务时出错。"
