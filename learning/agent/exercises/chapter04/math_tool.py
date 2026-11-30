from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from tool_executor import ToolInputError


class MathTools:
    def calculate(self, expression: str) -> str:
        expression = expression.strip()
        if not expression:
            raise ToolInputError("请提供一个算式")

        query = urlencode({"expr": expression})
        url = f"https://api.mathjs.org/v4/?{query}"

        try:
            with urlopen(url, timeout=5) as response:
                return response.read().decode("utf-8").strip()
        except HTTPError as error:
            if error.code == 400:
                raise ToolInputError("算式语法有误") from error
            return f"计算服务返回错误：HTTP {error.code}。"
        except (URLError, TimeoutError):
            return "计算失败：暂时无法连接 Math.js。"
