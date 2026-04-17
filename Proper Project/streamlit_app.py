import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

load_dotenv()

# --- AESTHETICS & UI DESIGN CONFIGURATION ---
st.set_page_config(page_title="MCP Universal Agent", page_icon="🤖", layout="centered")

st.markdown("""
<style>
    /* Premium dark mode glassmorphism overrides */
    .stApp {
        background: linear-gradient(135deg, #0e1117 0%, #161b22 100%);
    }
    .stChatMessage {
        border-radius: 12px;
        padding: 5px 15px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(8px);
        margin-bottom: 12px;
    }
    .stChatMessage:hover {
        background: rgba(255, 255, 255, 0.05);
        transition: 0.3s ease;
    }
    /* Elegant modern typography */
    h1, h2, h3 {
        font-family: 'Inter', system-ui, sans-serif;
        font-weight: 600;
        background: -webkit-linear-gradient(45deg, #4da3ff, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* Hide basic footer styling for clean look */
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.title("🤖 FastMCP Cloud Assistant")
st.markdown("An intelligent, agentic bridge connected to your **local Python tools** and **cloud databases**.")
st.divider()

# --- MCP CONFIGURATION ---
SERVERS = {
    "math": {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "fastmcp", "run", "/Users/vikrmaditya/Downloads/Code/MCP/math_server.py"]
    },
    "expense": {
        "transport": "streamable_http",
        "url" : "https://kyunbhaii-mcp.fastmcp.app/mcp",
        "headers": {
            "Authorization": f"Bearer {os.getenv('FASTMCP_TOKEN')}"
        }
    }
}

# --- ASYNC AI LOOP ---
async def process_agent_logic(user_prompt: str):
    """
    Seamless reactive loop checking for tool_calls sequentially until final text output.
    """
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()
    
    named_tools = {t.name: t for t in tools}
    
    llm = ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    
    # 1. Inject Human Prompt
    st.session_state.messages.append(HumanMessage(content=user_prompt))
    
    with st.spinner("🧠 Analyzing Request..."):
        response = await llm_with_tools.ainvoke(st.session_state.messages)
        st.session_state.messages.append(response)
        
        # 2. Smart Agent Loop to handle parallel and sequential tool calls
        circuit_breaker = 0
        while getattr(response, "tool_calls", None) and circuit_breaker < 5:
            tool_messages_container = []
            
            for tc in response.tool_calls:
                selected_tool = tc["name"]
                selected_args = tc["args"]
                
                # Visual UI hint
                st.toast(f"Invoking {selected_tool}...", icon="⚡")
                
                tool_result = await named_tools[selected_tool].ainvoke(selected_args)
                
                tool_messages_container.append(
                    ToolMessage(
                        content=str(tool_result[0]["text"]), 
                        tool_call_id=tc["id"],
                        name=selected_tool
                    )
                )

            st.session_state.messages.extend(tool_messages_container)
            
            with st.spinner("🔄 Reviewing tool calculations..."):
                response = await llm_with_tools.ainvoke(st.session_state.messages)
                st.session_state.messages.append(response)
                
            circuit_breaker += 1
            
        return response.content

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DISPLAY CHAT HISTORY ---
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user", avatar="👤"):
            st.write(msg.content)
    elif isinstance(msg, AIMessage) and msg.content:
        # We only render AI messages that have actual conversational content, 
        # bypassing the awkward empty text blocks that happen during tool-calling hops.
        with st.chat_message("assistant", avatar="✨"):
            st.markdown(msg.content)

# --- USER INPUT LISTENER ---
if prompt := st.chat_input("Add a grocery expense or ask a math question..."):
    # 1. Immediately render to UI
    with st.chat_message("user", avatar="👤"):
        st.write(prompt)
        
    # 2. Trigger asynchronous reasoning agent
    try:
        final_answer = asyncio.run(process_agent_logic(prompt))
        
        # 3. Output to UI
        with st.chat_message("assistant", avatar="✨"):
            st.markdown(final_answer)
    except Exception as e:
        with st.chat_message("assistant", avatar="⚠️"):
            if "401" in str(e):
                st.error("Authentication Error: You need to add FASTMCP_TOKEN to your .env file!")
            else:
                st.error(f"Application crash string: {str(e)}")
