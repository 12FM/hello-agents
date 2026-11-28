"""DeepSeek 官方 HTTP 接口客户端。"""
import requests


class DeepSeekClient:
    """通过 requests 调用 DeepSeek。"""

    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key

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
            print("DeepSeek 响应成功。")
            return answer
        except Exception as error:
            # 不输出完整请求或响应，避免敏感信息进入日志。
            print(f"DeepSeek 调用失败: {type(error).__name__}")
        return "错误:调用 DeepSeek 服务时出错。"
