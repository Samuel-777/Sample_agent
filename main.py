from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# from langchain_anthropic import ChatAnthropic # optional
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
from models.ResearchResponse import ResearchResponse as rResponse
from tools import search_tool, wiki_tool, save_tool
import os

load_dotenv() # Loading the credentials from .env file

# We are using OpenAI and Anthropic to get a response to 
# prompts in a specific format
# There are rate limits to using LLMs

llm2 = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    max_retries=2
)
# response = llm2.invoke("What is the meaning of life?")
# print(response) # Gives a response to the question asked (simple LLM functionality)

parser = PydanticOutputParser(pydantic_object = rResponse)

# Prompt Template (for any queries asked)
prompt = ChatPromptTemplate.from_messages(
    [   # You can get the information from LangChain documentation
        (   # System message to the LLM on its reponsibilities
            "system",
            """
            You are a professional research assistant.

            Your responsibilities:

            1. Understand the user's research query.
            2. Use the available tools to retrieve relevant information.
            3. Avoid repeating searches unnecessarily.
            4. Summarize the retrieved information accurately.
            5. Include the sources used during research.
            6. Record the tools used during research.
            7. Return the final answer in the specified JSON format.

            Do not invent sources or research findings.

            {format_instructions}
            """
        ),
        ("placeholder", "{chat_history}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
).partial(format_instructions = parser.get_format_instructions())

"""
    There are 4 prompt variables
    1. format_instructions: filled in by partial()
    2. chat_history: filled in by AgentExecutor()
    3. agent_scratchpad: filled in by agent_scratchpad
    4. query: filled in by agent_executor.invoke() 
""" 
tools = [wiki_tool, save_tool]
agent = create_tool_calling_agent(
    llm = llm2,
    prompt = prompt,
    tools=tools
)

agent_executor = AgentExecutor(
    agent = agent, 
    tools=tools, 
    verbose=False,    # To see the thought process of the agent (no need for now to avoid the callback)
    max_iterations=10, # Limits repeated tool calls
    handle_parsing_errors=True
)
query = input("What can I help you Research?: ")
raw_response = agent_executor.invoke({"query": query})

try:
    structured_response = parser.parse(raw_response.get("output"))
    print(structured_response)
except Exception as e:
    print("Error parsinf response: ", e)
    print("Raw Response: ", raw_response)

# Invoke the LLM directly
# response = llm2.invoke(
#     prompt.format_messages(
#         query="What is the capital of France?",
#         name="Alice",
#         chat_history=[],
#         agent_scratchpad=[]
#     )
# )

# print(response.content)