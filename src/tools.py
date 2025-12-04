# src/tools.py
import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from tavily import TavilyClient

load_dotenv()

@tool
def web_search(query: str):
    """
    联网搜索工具。
    当你需要事实、数据、新闻、论文或者由于不知道某事而无法反驳对方时，必须使用此工具。
    输入：搜索关键词。
    """
    try:
        tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        # 使用 advanced 模式，搜索深度更深
        response = tavily.search(query=query, search_depth="advanced", max_results=3)
        
        context = []
        for result in response['results']:
            context.append(f"来源: {result['title']}\n内容: {result['content']}\n")
        
        return "\n---\n".join(context)
    except Exception as e:
        return f"搜索失败: {str(e)}"