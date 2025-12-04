# ⚖️ DeepDebate Pro: 循证 AI 辩论系统

![Status](https://img.shields.io/badge/Status-Completed-success)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Stack](https://img.shields.io/badge/LangGraph-DeepSeek-Tavily)

> **"Facts over Rhetoric."**
> 这是一个基于 **LangGraph** 和 **DeepSeek** 构建的下一代 AI 辩论系统。与传统的“角色扮演”不同，本项目实现了 **Evidence-based Debate (循证辩论)** —— 双方辩手在发言前会自动联网搜索权威证据，用事实互怼，最后由裁判基于逻辑链条给出客观裁决。

---

## 📸 Demo 演示

*(建议运行程序后截图，保存为 assets/demo.png)*
![App Screenshot](assets/demo.png)
---

## 🌟 核心突破 (Why Pro?)

本项目解决了传统 LLM 辩论的 **"幻觉"** 和 **"空谈"** 问题：

1.  **循证架构 (Evidence-First)**: 集成 `Tavily` 搜索工具，强制 Agent "先查证，后发言"。反方会自动搜索正方的漏洞数据进行反驳。
2.  **图谱编排 (Graph-based Workflow)**: 使用 `LangGraph` 构建状态机，管理辩论的轮次、状态流转和裁判介入逻辑，比死板的 Chain 更灵活。
3.  **多智能体博弈 (Multi-Agent Game)**:
    * 🟦 **正方**: 进攻型 Agent，搜集支持性证据。
    * 🟥 **反方**: 防御/反击型 Agent，搜集矛盾性证据。
    * 👨‍⚖️ **裁判**: 逻辑校验型 Agent，基于证据链判定胜负。

---

## 🏗️ 系统架构 (LangGraph State Machine)

```mermaid
graph TD
    Start[开始] --> P[🟦 正方 Agent]
    
    subgraph "辩手思考循环"
        P -- 1. 思考观点 --> Search1[🔍 调用搜索工具]
        Search1 -- 2. 获取证据 --> P
        P -- 3. 输出论点 --> O[🟥 反方 Agent]
        
        O -- 1. 分析漏洞 --> Search2[🔍 调用搜索工具]
        Search2 -- 2. 获取反证 --> O
        O -- 3. 输出反驳 --> Check{轮次判断}
    end
    
    Check -- 未满3轮 --> P
    Check -- 已满3轮 --> J[👨‍⚖️ 裁判 Agent]
    J --> End[结束]
```
--- 
## 🛠️ 技术栈
- **核心大脑**: DeepSeek-V3 (兼容 OpenAI SDK)
- **流程编排**: LangGraph (StateGraph 状态机)
- **工具调用**: LangChain Tool Calling Agent
- **联网搜索**: Tavily API (专为 LLM 优化的搜索引擎)
- **前端界面**: Streamlit


## 🚀 快速启动
### 1. 克隆仓库
```bash
git clone [https://github.com/rgnp/DeepDebate-Pro.git](https://github.com/rgnp/DeepDebate-Pro.git)
cd DeepDebate-Pro
```

### 2. 环境配置
```bash
# 强烈建议使用虚拟环境，防止依赖冲突
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装锁定版本的依赖 (解决 LangChain 版本兼容性问题)
pip install -r requirements.txt
```

### 3. 配置密钥
在根目录新建 `.env` 文件：
```Code snippet
# 大模型服务
DEEPSEEK_API_KEY=sk-xxxxxx
DEEPSEEK_BASE_URL=[https://api.deepseek.com](https://api.deepseek.com)

# 搜索服务 (获取: tavily.com)
TAVILY_API_KEY=tvly-xxxxxx
```

### 4. 启动辩论场
```bash
streamlit run src/app.py
```


## 📝 开发心得
- **版本地狱与逃生**: 在开发过程中遇到了 LangChain 新旧版本 create_tool_calling_agent 的兼容性问题，最终通过锁定 requirements.txt 版本解决。

- **Agent 的“手”**: 深刻理解了 Function Calling 是连接大模型与真实世界的桥梁。

- **真理越辩越明**: 观察发现，引入外部搜索后，AI 的幻觉率显著降低，辩论内容的深度和可信度大幅提升。

Created by [RGNP] - AI Engineering Journey Week 5.