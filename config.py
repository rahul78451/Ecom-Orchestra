import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv(override=True)

llm = LLM(
    model="gemini/gemini-3.5-flash-lite",   # change the model name here only
    api_key=os.environ["GEMINI_API_KEY"],
)