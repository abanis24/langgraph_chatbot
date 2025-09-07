import os
import subprocess
import urllib.parse
import json
from groq import Groq
import speech_recognition as sr
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from typing_extensions import TypedDict, Optional, Literal
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv
load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY environment variable is not set")


APP_COMMANDS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe"
}

class AudioInput(TypedDict):
    user_query: str
    app_name: Optional[str]
    url: Optional[str]
    action: Optional[Literal["search_google", "search_any_website"]]
    output: Optional[str]

# @tool
# def open_application(app_name: str) -> str:
#     """Opens the specified application. Available applications: chrome"""
#     app_name = app_name.strip().lower()
#     if app_name in APP_COMMANDS:
#         try:
#             subprocess.Popen(APP_COMMANDS[app_name])
#             return f"Successfully opened {app_name}"
#         except Exception as e:
#             return f"Error opening {app_name}: {str(e)}"
#     else:
#         return f"Application {app_name} not found. Available applications: {', '.join(APP_COMMANDS.keys())}"
    


# SEARCH_URLS = {
#     "amazon": "https://www.amazon.in/s?k={query}",
#     "flipkart": "https://www.flipkart.com/search?q={query}",
#     "google": "https://www.google.com/search?q={query}"
# }

# def build_search_url(query):
#     if "amazon" in query.strip().lower():
#         return f"{SEARCH_URLS['amazon']}/search?q={query}"
#     elif "flipkart" in query.strip().lower():
#         return f"{SEARCH_URLS['flipkart']}/search?q={query}"
#     else:
#         return f"{SEARCH_URLS['google']}/search?q={query}"

# @tool
def search_any_website(state: AudioInput) -> AudioInput:
    """Opens the chrome browser and navigate to the particular webiste using the URL and search for the query"""
    query = state["user_query"]
    url = state["url"]
    chrome_path = APP_COMMANDS.get("chrome")
    if chrome_path:
        search_query = urllib.parse.quote_plus(query)
        search_url = url+f"/search?q={search_query}"
        subprocess.Popen([chrome_path, search_url])
        state["output"] = f"Opened browser to search for: {query}"
    else:
        state["output"] = "Chrome application path not found."
    return state
    

# @tool
def search_google(state: AudioInput) -> AudioInput:
    """Queries a search engine and returns the top result snippet."""
    query = state["user_query"]
    chrome_path = APP_COMMANDS.get("chrome")
    if chrome_path:
        search_query = urllib.parse.quote_plus(query)
        url = state['url']+f"/search?q={search_query}"
        subprocess.Popen([chrome_path, url])
        state["output"] = f"Opened browser to search for: {query}"
    else:
        state["output"] = "Chrome application path not found."
    return state


# Initialize recognizer
# r = sr.Recognizer()

# with sr.Microphone() as source:
#     print("Please say something:")
#     audio = r.listen(source)

# with open("audio.wav", "wb") as f:
#     f.write(audio.get_wav_data())

# client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# filename = "audio.wav"

# with open(filename, "rb") as file:
#     transcription = client.audio.transcriptions.create(
#       file=(filename, file.read()),
#       model="whisper-large-v3",
#       response_format="verbose_json",
#     )
#     print(transcription.text)

# user_query = transcription.text

# llm = init_chat_model("openai/gpt-oss-120b", model_provider="groq", temperature=0.7, api_key=os.getenv("GROQ_API_KEY"))

# llm_with_tools = llm.bind_tools([open_application, search_google, search_any_website])

# template = """You are a helpful AI assistant that can open applications and perform some search action. You have access to the following tool:
#             'open_application': Opens the specified application (available: chrome)
#             'search_google': Searches Google and returns the top result snippet.

#             When a user asks to perform some action, You must use the appropriate tool.

#             If a user mentions a particular website then you need to use the search_google tool to get the relevant information.

#             User Request: {query}
#             """

# prompt = PromptTemplate(template=template, input_variables=["query"])

# print("Opening the application based on the audio command...")
# response = llm_with_tools.invoke(prompt.format(query=user_query))

# print(response)

# Execute tool calls if present
# if hasattr(response, 'tool_calls') and response.tool_calls:
#     for tool_call in response.tool_calls:
#         if tool_call['name'] == 'open_application':
#             result = open_application.invoke({"app_name": tool_call['args']['app_name']})
#             print(result)
#         if tool_call['name'] == 'search_google':
#             result = search_google.invoke({"query": tool_call['args']['query']})
#             print(result)
#         if tool_call['name'] == 'search_any_website':
#             result = search_any_website.invoke({"url": tool_call['args']['url'], "query": tool_call['args']['query']})
#             print(result)
# else:
#     print(response.content if hasattr(response, 'content') else response)


# from user input findout the app_name and url 
def intent_analyser(state: AudioInput) -> AudioInput:

    template = """You are an intent detection AI assistant.
    Based on the user query, you role is to determine the URL of the asked site and the action to be performed.
    Your response should be in the JSON format with two keys 'url' and 'action'.
    If you don't find any particular website then in fallback cases use google as the default website.
    query : {query}
    """

    prompt = PromptTemplate(template=template, input_variables=["query"])

    llm = init_chat_model("openai/gpt-oss-120b", model_provider="groq", temperature=0.7, api_key=os.getenv("GROQ_API_KEY"))

    response = llm.invoke(prompt.format(query=state["user_query"]))
    response = json.loads(response.content)
    print("Predicted Intent:", response)
    return {**state,
            "url": response.get("url", None),
            "action": "search_google" if response.get('action')=="google" else "search_any_website" 
           }


def build_graph():
    graph = StateGraph(AudioInput)
    graph.add_node("Intent Analysis", intent_analyser)
    # graph.add_node("Open Application", open_application)
    graph.add_node("Search Google", search_google)
    graph.add_node("Search Any Website", search_any_website)

    graph.add_edge(START, "Intent Analysis")
    graph.add_conditional_edges("Intent Analysis", lambda state: state["action"],{
        "search_google": "Search Google",
        "search_any_website": "Search Any Website"
    })
    # graph.add_edge("Open Application", END)
    graph.add_edge("Search Google", END)    
    graph.add_edge("Search Any Website", END)

    return graph.compile()



if __name__ == "__main__":
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print("Please say something:")
        audio = r.listen(source)

    with open("audio.wav", "wb") as f:
        f.write(audio.get_wav_data())

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    filename = "audio.wav"

    with open(filename, "rb") as file:
        transcription = client.audio.transcriptions.create(
        file=(filename, file.read()),
        model="whisper-large-v3",
        response_format="verbose_json",
        )
        print(transcription.text)

    user_query = transcription.text
    initial_state = AudioInput(user_query=user_query, app_name=None, url=None, action=None, output=None)
    graph = build_graph()
    final_state = graph.invoke(initial_state)
    print("Final State:", final_state)



