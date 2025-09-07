from langchain_core.prompts import PromptTemplate
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict, Literal, Optional
from langchain_community.utilities.wikipedia import WikipediaAPIWrapper
from langchain_community.utilities.arxiv import ArxivAPIWrapper
import os
from dotenv import load_dotenv

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
api_key = os.getenv("GROQ_API_KEY")

class ChatInput(TypedDict):
    user_query: str
    intent: Optional[Literal["research", "wikipedia"]]
    output: Optional[str]

llm = init_chat_model("openai/gpt-oss-120b", model_provider="groq", temperature=0.7, api_key=api_key, max_tokens=1000)

def intent_analyser(state: ChatInput) -> ChatInput:
    template = """You are a helpful AI assistant. Based on the user query, determine if the query needs Wikipedia information or research paper information.
            Output ONLY the word 'wikipedia' or 'research' without any other text.

            User Query: {query}

            Output (only 'wikipedia' or 'research'):"""

    prompt = PromptTemplate(template=template, input_variables=["query"])

    intent = llm.invoke(prompt.format(query=state["user_query"]))
    print(f"Predicted Intent: {intent.content}")
    state["intent"] = intent.content.strip().lower()    
    return state


def get_wikipedia_data(state:ChatInput) -> ChatInput:
    wiki = WikipediaAPIWrapper()
    if state["intent"] == "wikipedia":
        wiki_data = wiki.run(state["user_query"])
        state["output"] = wiki_data
    return state

def get_arxiv_data(state:ChatInput) -> ChatInput:
    arxiv = ArxivAPIWrapper(top_k_results=1)
    if state["intent"] == "research":
        arxiv_data = arxiv.run(state["user_query"])
        state["output"] = arxiv_data
    return state



if __name__ == "__main__":
    user_query = input("Enter your query: ")
    
    graph = StateGraph(ChatInput)

    graph.add_node("Intent Analysis", intent_analyser)
    graph.add_node("Wikipedia Data", get_wikipedia_data)
    graph.add_node("Arxiv Data", get_arxiv_data)

    graph.add_edge(START, "Intent Analysis")
    graph.add_conditional_edges("Intent Analysis", lambda state: state["intent"],{
        "wikipedia": "Wikipedia Data",
        "research": "Arxiv Data"
    })
    graph.add_edge("Wikipedia Data", END)   
    graph.add_edge("Arxiv Data", END)

    compiled_graph = graph.compile()

    initial_state = ChatInput(user_query=user_query, intent=None, output=None)
    response = compiled_graph.invoke(initial_state)
    print(f"Response: {response['output'] if response['output'] else 'No response generated.'}")