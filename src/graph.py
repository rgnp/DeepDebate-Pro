import os
from typing import List, TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from tools import web_search # 导入工具

load_dotenv()

# --- 1. 定义状态 ---
class DebateState(TypedDict):
    messages: List[BaseMessage]
    turn_count: int

# --- 2. 核心：Agent 工厂函数 ---
# 这是一个“造人”函数。你给它一个人设，它还你一个“会用工具的 Agent”
def create_debater_agent(system_persona, tools):
    llm = ChatOpenAI(
        model="deepseek-chat",
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL"),
        temperature=0.5# 稍微严谨点，因为要引用事实
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_persona),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm,tools,prompt)
    # verbose=True 让你在后台看到它是不是真的去搜了
    return AgentExecutor(
        agent=agent, 
        tools=tools, 
        verbose=True
    )

# --- 3. 辅助函数：格式化历史记录 ---
def format_history(messages: List[BaseMessage]) -> str:
    history_text = ""
    for i, msg in enumerate(messages):
        if i == 0: history_text += f"【辩题】: {msg.content}\n\n"
        elif i % 2 == 1: history_text += f"【正方】: {msg.content}\n\n"
        else: history_text += f"【反方】: {msg.content}\n\n"
    return history_text

# --- 4. 定义节点 (Nodes) ---
def proponent_node(state: DebateState):
    """正方：会联网的辩手"""
    history = format_history(state["messages"])

    # 构造能够使用工具的 Agent
    agent_executor = create_debater_agent(
        system_persona="""
        你是一名【正方辩手】。你必须坚定支持辩题。
        你的核心能力是【引用事实】。
        不要空谈，请使用 web_search 工具去搜索相关数据、新闻或论文来支持你的观点。
        如果反方提出了质疑，请搜索反驳的证据。
        发言控制在 150 字以内，必须包含“根据搜索结果...”字样。
        """,
        tools=[web_search] # 给它搜索工具
    )

    # 执行 Agent
    response = agent_executor.invoke(
        {"input": f"这是目前的辩论记录：\n{history}\n\n轮到你了，请发言。",
        "chat_history": [] }# 这里我们手动把历史塞进 input 了，简化处理
    )

    return {
        "messages": state["messages"] + [HumanMessage(content=response["output"])],
        "turn_count": state["turn_count"] + 1
    }

def opponent_node(state: DebateState):
    """反方：会联网的辩手"""
    history = format_history(state["messages"])

    agent_executor = create_debater_agent(
        system_persona="""
        你是一名【反方辩手】。你必须坚定反对辩题。
        你是一个“打假斗士”。请使用 web_search 工具去搜索证据，专门寻找正方观点的漏洞。
        例如，如果正方说某技术很成熟，你就去搜该技术的事故新闻。
        发言控制在 150 字以内，必须犀利。
        """,
        tools=[web_search] # 给它搜索工具
    )

    response = agent_executor.invoke({
        "input": f"这是目前的辩论记录：\n{history}\n\n轮到你了，请反驳。",
        "chat_history": []
    })

    return {"messages": state["messages"] + [HumanMessage(content=response['output'])]}

def judge_node(state: DebateState):
    """裁判：不需要联网，只需要逻辑判断"""
    history = format_history(state["messages"])
    llm = ChatOpenAI(
        model="deepseek-chat",
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL")
    )

    prompt = f"""
    {history}
    ---
    辩论结束。你是裁判。
    请基于双方提供的【证据强度】和【逻辑链条】判定胜负。
    哪一方引用的事实更具说服力？
    """

    response = llm.invoke([SystemMessage(content="你是一名公正的法官。"), HumanMessage(content=prompt)])
    return {"messages": state["messages"] + [response]}

# --- 5. 路由与图 ---
def router(state: DebateState):
    if state["turn_count"] >= 3: return "judge"
    else: return "continue"

workflow = StateGraph(DebateState)
workflow.add_node("proponent", proponent_node)
workflow.add_node("opponent", opponent_node)
workflow.add_node("judge", judge_node)

workflow.set_entry_point("proponent")
workflow.add_edge("proponent", "opponent")
workflow.add_conditional_edges("opponent", router, {"continue": "proponent", "judge": "judge"})
workflow.add_edge("judge", END)

debate_graph = workflow.compile()