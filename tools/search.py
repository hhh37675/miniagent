import requests
import json


def real_search_func(query: str) -> str:
    """使用国内的博查 (Bocha) API 执行的网页搜索"""

    API_KEY = "sk-1e4dd0936bbc40c0952d45ce66d54248"
    url = "https://api.bochaai.com/v1/web-search"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # 请求参数：限制返回1条结果，避免超出上下文长度
    payload = {
        "query": query,
        "count": 2
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()  # 检查 HTTP 错误
        data = response.json()

        # 解析博查返回的数据结构
        webpages = data.get("data", {}).get("webPages", {}).get("value", [])
        if not webpages:
            return f"未找到关于 '{query}' 的相关结果。"

        # 提取标题、摘要和来源，拼接成大模型容易理解的纯文本格式
        formatted_results = []
        for i, page in enumerate(webpages):
            title = page.get("name", "无标题")
            snippet = page.get("snippet", "无内容")
            site = page.get("siteName", "未知来源")
            formatted_results.append(f"[结果 {i + 1}] 来源: {site}\n标题: {title}\n摘要: {snippet}")

        # 将多条结果合并为一段字符串返回给大模型
        return "\n\n".join(formatted_results)

    except requests.exceptions.RequestException as e:
        return f"Search Error: 搜索请求失败 - {str(e)}"
    except Exception as e:
        return f"Search Error: 解析结果失败 - {str(e)}"


# 定义供大模型理解的 Schema
SCHEMA = {
    "name": "search",
    "description": "Search the internet for real-time information, news, and facts.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The exact search query to look up on the internet."
            }
        },
        "required": ["query"]
    },
    "func": real_search_func
}