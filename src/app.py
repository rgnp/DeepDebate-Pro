import streamlit as st
from langchain_core.messages import HumanMessage
from graph import debate_graph

st.set_page_config(page_title="DeepDebate Pro", layout="centered")

st.title("⚖️ DeepDebate Pro: 循证辩论系统")
st.caption("Powered by LangGraph Agent & Tavily Search")
st.info("💡 双方辩手都会自动上网搜索证据互怼，请耐心等待思考...")

topic = st.text_input("请输入辩论话题", "现在是买入英伟达股票的好时机吗？")

if st.button("开始辩论"):
    if not topic:
        st.warning("请先输入话题！")
    else:
        initial_state = {
            "messages": [HumanMessage(content=f"辩题：{topic}")],
            "turn_count": 0
        }

        st.subheader("🔥 辩论直播")

        # 运行图
        events = debate_graph.stream(initial_state)

        for event in events:
            for node_name, node_state in event.items():
                latest_msg = node_state["messages"][-1]
                content = latest_msg.content

                # 使用不同的头像和颜色
                if node_name == "proponent":
                    with st.chat_message("assistant", avatar="🟦"):
                        st.write("**【正方 (搜索中...)】**")
                        st.markdown(content)
                        
                elif node_name == "opponent":
                    with st.chat_message("assistant", avatar="🟥"):
                        st.write("**【反方 (查证中...)】**")
                        st.markdown(content)
                        
                elif node_name == "judge":
                    st.divider()
                    with st.chat_message("assistant", avatar="👨‍⚖️"):
                        st.success(f"**【裁判裁决】**:\n\n{content}")