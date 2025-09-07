from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from langchain_community.tools.playwright.utils import create_async_playwright_browser, create_sync_playwright_browser
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate
from langgraph.prebuilt import create_react_agent
import os
from dotenv import load_dotenv
load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set")

sync_browser = create_sync_playwright_browser()
toolkit = PlayWrightBrowserToolkit(sync_browser=sync_browser)
tools = toolkit.get_tools()

llm = init_chat_model("openai/gpt-oss-120b", model_provider="groq", temperature=0.7, api_key=api_key, max_tokens=1000)

# prompt = """You are an AI assistant with access to a browser. Use the browser to search for products on e-commerce websites like Amazon and Flipkart, and provide accurate information based on the search results.
# When given a query, follow these steps:

# 1. Use the browser tool to navigate to the e-commerce website (e.g., Amazon or Flipkart).
# 2. Use the search functionality on the website to find the product mentioned in the query.
# 3. Extract relevant information such as product name, price, and availability from the search results.
# 4. Provide a concise and accurate response based on the extracted information.
# Query : {query}
# """
# prompt = PromptTemplate(template=prompt, input_variables=["query"])

agent = create_react_agent(llm, tools)

# print(agent.invoke(prompt.format(query="Search for the latest iPhone on Amazon and tell me the price of the first product listed.")))
result = agent.invoke(
    {"messages": [("user", "Search for the latest iPhone on Amazon and tell me the price of the first product listed.")]}
)
print(result)
