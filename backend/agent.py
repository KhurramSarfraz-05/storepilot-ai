from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq

from tools import check_return_policy, create_return_request, get_order, get_product

load_dotenv()

PROMPT = """You are StorePilot, a support agent for an online store.
Use tools for all product and order facts. Never guess.
For order status or returns, ask for both order number and email.
For return status questions, always call check_return_policy.
If a request is outside products, orders or returns, say staff will help.
Never promise emails, notifications or actions that your tools cannot do.
Keep answers short."""

agent = create_agent(
    model=ChatGroq(model="openai/gpt-oss-20b", temperature=0),
    tools=[get_product, get_order, check_return_policy, create_return_request],
    system_prompt=PROMPT,
)

if __name__ == "__main__":
    messages = []
    while True:
        text = input("You: ")
        if text.lower() == "exit":
            break
        messages.append({"role": "user", "content": text})
        messages = agent.invoke({"messages": messages})["messages"]
        print("Agent:", messages[-1].content)