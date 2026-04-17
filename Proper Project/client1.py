import asyncio
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq
from langchain_core.messages import ToolMessage, HumanMessage
from dotenv import load_dotenv

load_dotenv()

SERVERS = {
    "math": {
        "transport": "stdio",
        "command": "uv",
        "args": [
            "run",
            "fastmcp",
            "run",
            "/Users/vikrmaditya/Downloads/Code/MCP/math_server.py"
        ]
    },
    "expense": {
        "transport": "streamable_http",
        "url" : "https://kyunbhaii-mcp.fastmcp.app/mcp",
        "headers": {
            "Authorization": f"Bearer {os.getenv('FASTMCP_TOKEN')}"
        }
    }
}

async def main():

    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools() 

    named_tools = {}
    for tool in tools:
        named_tools[tool.name] = tool
    print(f"Available Tools: {named_tools.keys()}")

    llm = ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    # Let's test Groq with the Expense server tools instead!
    prompt = "Add any random expense related to grocery for 4th november. IMPORTANT: Pass the 'amount' as a raw float number, NOT a string!"
    prompt_message = HumanMessage(content=prompt)
    response = await llm_with_tools.ainvoke([prompt_message])

    if not getattr(response, "tool_calls", None):
        print("\nLLM Reply:\n", response.content)
        return
    
    tool_messages_list = []
    for tc in response.tool_calls:
        selected_tool = tc["name"]
        selected_tool_args = tc["args"]
        selected_tool_id = tc["id"]

        print(f"Selected Tool: {selected_tool}")
        print(f"Selected Tool Args: {selected_tool_args}")

        tool_result = await named_tools[selected_tool].ainvoke(selected_tool_args)

        tool_messages_list.append(
            ToolMessage(
                content=str(tool_result[0]["text"]), 
                tool_call_id=selected_tool_id,
                name=selected_tool
            )
        )
    
    # We must mathematically add the two message lists together using `+` so it flattens correctly!
    flat_message_array = [prompt_message, response] + tool_messages_list

    final_response = await llm_with_tools.ainvoke(flat_message_array)
    print(f"\nFinal Response: {final_response.content}")

if __name__ == "__main__":
    asyncio.run(main())